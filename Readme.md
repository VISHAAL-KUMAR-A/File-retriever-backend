# Chatbot Backend - Django REST API

A Django REST Framework-based backend for an intelligent chatbot that helps users find and manage files stored in AWS S3. The chatbot uses GROQ's LLM API to provide natural language interaction for file retrieval and management.

## 🚀 Features

- **Intelligent File Search**: Uses GROQ's Llama 3.3 70B model to help users find files using natural language
- **AWS S3 Integration**: Upload, store, and retrieve PDF files from AWS S3
- **Chat Management**: Create, retrieve, and delete chat sessions with message history
- **RESTful API**: Clean and well-structured API endpoints
- **File Upload**: Support for PDF file uploads with validation
- **Presigned URLs**: Secure temporary URLs for file access
- **CORS Enabled**: Ready for frontend integration

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- AWS Account with S3 bucket
- GROQ API Key

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd chatbot-backend
```

### 2. Create a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the `chatbot` directory (`chatbot-backend/chatbot/.env`) with the following content:

```env
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
AWS_STORAGE_BUCKET_NAME=your_s3_bucket_name
AWS_S3_REGION_NAME=your_aws_region

GROQ_API_KEY=your_groq_api_key
```

**Important:** Never commit the `.env` file to version control. It's already included in `.gitignore`.

### 5. Run database migrations

```bash
cd chatbot
python manage.py makemigrations
python manage.py migrate
```

### 6. Create a superuser (optional)

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## 📦 Dependencies

- **Django 5.1.4** - Web framework
- **Django REST Framework 3.15.2** - REST API toolkit
- **django-cors-headers 4.6.0** - CORS handling
- **boto3 1.35.76** - AWS SDK for Python
- **groq 0.13.0** - GROQ API client
- **python-dotenv 1.0.1** - Environment variable management
- **Pillow 11.0.0** - Image processing library

## 🔌 API Endpoints

### Chat Management

#### Create New Chat
```http
POST /api/v1/chat/new
Content-Type: application/json

{
  "title": "New Chat"
}
```

#### Send Message
```http
POST /api/v1/chat/send-messages
Content-Type: application/json

{
  "id": "chat-uuid",
  "message": "Find me files about project alpha"
}
```

#### Get Chat History
```http
GET /api/v1/chat/{chat_id}/history
```

#### List All Chats
```http
GET /api/v1/chat/list
```

#### Delete Chat
```http
DELETE /api/v1/chat/{chat_id}/delete
```

### File Management

#### Upload File
```http
POST /api/v1/upload-file
Content-Type: multipart/form-data

file: [PDF file]
```

#### List S3 Files
```http
GET /api/v1/files/list
```

## 🗄️ Database Schema

### Chat Model

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key (auto-generated) |
| title | CharField | Chat title (default: "New Chat") |
| messages | JSONField | Array of message objects |
| created_at | DateTimeField | Timestamp of creation |

### Message Object Structure

```json
{
  "role": "user|assistant",
  "content": "message text",
  "timestamp": "ISO 8601 timestamp"
}
```

## 🔒 Security Notes

1. **Environment Variables**: All sensitive credentials are stored in `.env` file
2. **CORS**: Currently set to allow all origins (change for production)
3. **Secret Key**: Change the Django SECRET_KEY in production
4. **Debug Mode**: Set `DEBUG = False` in production
5. **File Upload**: Maximum file size is 10MB
6. **File Type**: Only PDF files are allowed for upload

## 🚀 Production Deployment

### Before deploying to production:

1. **Update Django Settings** (`chatbot/settings.py`):
   ```python
   DEBUG = False
   ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
   
   # Update CORS settings
   CORS_ALLOW_ALL_ORIGINS = False
   CORS_ALLOWED_ORIGINS = [
       "https://yourdomain.com",
   ]
   ```

2. **Generate a new SECRET_KEY**:
   ```python
   from django.core.management.utils import get_random_secret_key
   print(get_random_secret_key())
   ```

3. **Use PostgreSQL or MySQL** instead of SQLite for production

4. **Set up static file serving**:
   ```bash
   python manage.py collectstatic
   ```

5. **Use a production WSGI server** like Gunicorn:
   ```bash
   pip install gunicorn
   gunicorn chatbot.wsgi:application
   ```

6. **Set up environment variables** on your hosting platform (don't use `.env` file in production)


## 🐛 Troubleshooting

### Common Issues

1. **AWS Credentials Error**
   - Verify your AWS credentials in `.env` file
   - Ensure your AWS IAM user has S3 access permissions

2. **GROQ API Error**
   - Check your GROQ API key is valid
   - Verify you have API credits remaining

3. **Database Errors**
   - Run `python manage.py migrate` to apply migrations
   - Delete `db.sqlite3` and run migrations again if needed

4. **CORS Errors**
   - Verify CORS settings in `settings.py`
   - Check frontend URL is allowed

## 📁 Project Structure

```
chatbot-backend/
├── chatbot/
│   ├── chatbot/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── inforetriever/
│   │   ├── migrations/
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── .env
│   ├── db.sqlite3
│   └── manage.py
├── .gitignore
├── requirements.txt
└── README.md
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License.

## 👥 Support

For issues and questions:
- Create an issue in the GitHub repository
- Contact the development team

## 🔄 Version History

- **v1.0.0** - Initial release
  - Chat management
  - File upload and retrieval
  - GROQ LLM integration
  - AWS S3 integration
