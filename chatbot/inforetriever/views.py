from django.shortcuts import render
import dotenv
import os
import boto3
from groq import Groq
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Chat
from .serializers import NewChatSerializer, MessagesSerializer, ChatHistorySerializer, ChatListSerializer
from datetime import datetime
# Create your views here.

# Load environment variables
dotenv.load_dotenv()

# Initialize AWS S3 client
s3_client = boto3.client(
    's3',
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
    region_name=os.getenv('AWS_S3_REGION_NAME')
)

# Initialize GROQ client
groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))


class new_chat(APIView):
    def post(self, request):
        try:
            serializer = NewChatSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({"message": "Chat created successfully"}, status=201)
            else:
                return Response(serializer.errors, status=400)
        except Exception as e:
            return Response({"message": "Error creating chat", "error": str(e)}, status=500)


class messages(APIView):
    def post(self, request):
        try:
            chat_id = request.data.get('id')
            user_message = request.data.get('message')

            if not chat_id:
                return Response({"error": "Chat ID is required"}, status=400)

            if not user_message:
                return Response({"error": "Message is required"}, status=400)

            try:
                chat = Chat.objects.get(id=chat_id)
            except Chat.DoesNotExist:
                return Response({"error": "Chat not found"}, status=404)

            # Add user message to chat history
            user_msg = {
                "role": "user",
                "content": user_message,
                "timestamp": datetime.now().isoformat()
            }
            chat.messages.append(user_msg)

            # Get list of files from S3
            bucket_name = os.getenv('AWS_STORAGE_BUCKET_NAME')
            try:
                response = s3_client.list_objects_v2(Bucket=bucket_name)
                files_list = []
                if 'Contents' in response:
                    files_list = [obj['Key'] for obj in response['Contents']]

                # Create context for LLM
                files_context = "\n".join([f"- {file}" for file in files_list])

                # Use GROQ to process the query
                system_prompt = f"""You are a helpful assistant that helps users find files from an S3 bucket.
The available files are:
{files_context}

When a user asks for a file, analyze their request and return the most relevant file name(s) from the list above.
If asking about a person, project, or department, look for those keywords in the file names.
Be precise and only return file names that exist in the list.
Format your response naturally, explaining which file(s) match their request and why."""

                completion = groq_client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    temperature=0.7,
                    max_tokens=1024,
                )

                ai_response = completion.choices[0].message.content

                # Add AI response to chat history
                ai_msg = {
                    "role": "assistant",
                    "content": ai_response,
                    "timestamp": datetime.now().isoformat()
                }
                chat.messages.append(ai_msg)
                chat.save()

                return Response({
                    "message": "Message processed successfully",
                    "data": {
                        "id": str(chat.id),
                        "user_message": user_msg,
                        "ai_response": ai_msg
                    }
                }, status=200)

            except Exception as s3_error:
                return Response({"error": f"S3 error: {str(s3_error)}"}, status=500)

        except Exception as e:
            return Response({"message": "Error processing message", "error": str(e)}, status=500)


class chat_history(APIView):
    def get(self, request, chat_id):
        try:
            chat = Chat.objects.get(id=chat_id)
            serializer = ChatHistorySerializer(chat)
            return Response({"message": "Chat history", "data": serializer.data}, status=200)
        except Chat.DoesNotExist:
            return Response({"error": "Chat not found"}, status=404)
        except Exception as e:
            return Response({"message": "Error getting chat history", "error": str(e)}, status=500)


class chat_list(APIView):
    def get(self, request):
        try:
            chats = Chat.objects.all().order_by('-created_at')
            serializer = ChatListSerializer(chats, many=True)
            return Response({"message": "Chat list", "data": serializer.data}, status=200)
        except Exception as e:
            return Response({"message": "Error getting chat list", "error": str(e)}, status=500)


class delete_chat(APIView):
    def delete(self, request, chat_id):
        try:
            chat = Chat.objects.get(id=chat_id)
            chat.delete()
            return Response({"message": "Chat deleted successfully"}, status=200)
        except Chat.DoesNotExist:
            return Response({"error": "Chat not found"}, status=404)
        except Exception as e:
            return Response({"message": "Error deleting chat", "error": str(e)}, status=500)


class upload_file(APIView):
    def post(self, request):
        try:
            # Get the uploaded file
            uploaded_file = request.FILES.get('file')

            if not uploaded_file:
                return Response({"error": "No file provided"}, status=400)

            # Validate file is a PDF
            if not uploaded_file.name.lower().endswith('.pdf'):
                return Response({"error": "Only PDF files are allowed"}, status=400)

            # Get bucket name
            bucket_name = os.getenv('AWS_STORAGE_BUCKET_NAME')

            # Upload to S3
            try:
                s3_client.upload_fileobj(
                    uploaded_file,
                    bucket_name,
                    uploaded_file.name,
                    ExtraArgs={'ContentType': 'application/pdf'}
                )

                # Generate presigned URL for the uploaded file
                presigned_url = s3_client.generate_presigned_url(
                    'get_object',
                    Params={'Bucket': bucket_name, 'Key': uploaded_file.name},
                    ExpiresIn=3600
                )

                return Response({
                    "message": "File uploaded successfully to S3",
                    "data": {
                        "filename": uploaded_file.name,
                        "size": uploaded_file.size,
                        "url": presigned_url
                    }
                }, status=201)

            except Exception as s3_error:
                return Response({"error": f"S3 upload error: {str(s3_error)}"}, status=500)

        except Exception as e:
            return Response({"message": "Error uploading file", "error": str(e)}, status=500)


class list_s3_files(APIView):
    def get(self, request):
        try:
            bucket_name = os.getenv('AWS_STORAGE_BUCKET_NAME')
            response = s3_client.list_objects_v2(Bucket=bucket_name)

            files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    # Generate presigned URL for file download
                    presigned_url = s3_client.generate_presigned_url(
                        'get_object',
                        Params={'Bucket': bucket_name, 'Key': obj['Key']},
                        ExpiresIn=3600  # URL expires in 1 hour
                    )

                    files.append({
                        'key': obj['Key'],
                        'size': obj['Size'],
                        'last_modified': obj['LastModified'].isoformat(),
                        'url': presigned_url
                    })

            return Response({
                "message": "Files retrieved successfully",
                "data": files,
                "count": len(files)
            }, status=200)
        except Exception as e:
            return Response({"message": "Error listing files", "error": str(e)}, status=500)
