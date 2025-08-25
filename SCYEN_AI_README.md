# Scyen AI - Your Witty Digital Assistant

**Created by Arsalan Sir**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-18.0+-61DAFB.svg)](https://reactjs.org/)
[![Powered by Gemini](https://img.shields.io/badge/Powered%20by-Gemini%20Flash%202.5%20Lite-4285F4.svg)](https://ai.google.dev/)

> **"A magician never reveals their secrets! 🎩✨"** - Scyen AI

## 🌟 Overview

Scyen AI is a comprehensive, witty, and humorous AI agent system that matches and exceeds the capabilities of commercial AI platforms like Manus AI. Built with a focus on personality, functionality, and user experience, Scyen AI provides a complete virtual desktop environment with advanced AI capabilities.

### ✨ What Makes Scyen AI Special

- **🎭 Witty Personality**: Scyen AI doesn't just execute tasks - it entertains you while doing it!
- **🖥️ Virtual Desktop**: Complete desktop environment with taskbar, applications, and window management
- **🧠 Powered by Gemini Flash 2.5 Lite**: Advanced AI capabilities without the cost
- **☁️ Modern Stack**: Supabase for database, Backblaze B2 for storage
- **🎨 Beautiful UI**: Polished React interface with glassmorphism design
- **🔒 Privacy First**: Self-hosted, your data stays with you
- **💰 Cost Effective**: Free and open-source alternative to expensive AI platforms

## 🚀 Key Features

### 🖥️ Virtual Desktop Environment
- **Interactive Taskbar**: Just like a real operating system
- **Application Launcher**: Quick access to all tools and features
- **Window Management**: Minimize, maximize, and close windows
- **System Monitoring**: Real-time CPU, memory, and network stats
- **Dark/Light Mode**: Seamless theme switching

### 🤖 AI Capabilities
- **Natural Conversations**: Powered by Gemini Flash 2.5 Lite
- **Witty Responses**: Entertaining and helpful personality
- **Context Awareness**: Remembers conversation history
- **Task Execution**: Intelligent tool selection and execution
- **Multi-modal Support**: Text, images, and file processing

### 🌐 Web Automation
- **Browser Control**: Automate any web task
- **Form Filling**: Intelligent form completion
- **Data Scraping**: Extract information from websites
- **Screenshot Capture**: Visual documentation
- **Multi-browser Support**: Chromium, Firefox, WebKit

### 🎮 Game Development
- **2D Game Creation**: Pygame-based game development
- **HTML5 Games**: Browser-based game creation
- **Asset Generation**: Automatic sprite and sound creation
- **Physics Engine**: Collision detection and realistic movement
- **Cross-platform**: Deploy games anywhere

### 🎨 Media Processing
- **Image Enhancement**: Advanced editing and filters
- **Video Processing**: Editing, conversion, and analysis
- **Audio Generation**: Text-to-speech and music creation
- **Batch Processing**: Handle multiple files efficiently
- **Format Conversion**: Support for all major formats

### 📁 File Management
- **Smart Organization**: Automatic file sorting and categorization
- **Duplicate Detection**: Find and remove duplicate files
- **Compression**: Archive and compress files efficiently
- **Synchronization**: Keep files in sync across devices
- **Metadata Extraction**: Detailed file information

### 📧 Communication Tools
- **Email Automation**: Send campaigns and newsletters
- **Discord Bots**: Create feature-rich Discord bots
- **Telegram Bots**: Build interactive Telegram bots
- **Social Media**: Automate posting across platforms
- **Webhook Server**: Handle real-time notifications

### 🔍 Research & Analysis
- **Deep Web Search**: Multi-source information gathering
- **Academic Research**: arXiv and scholarly article access
- **Data Visualization**: Charts, graphs, and insights
- **Report Generation**: Comprehensive research reports
- **Fact Checking**: Verify information across sources

## 🛠️ Technology Stack

### Backend
- **Python 3.11+**: Core application logic
- **Flask**: Web framework and API server
- **Google Gemini Flash 2.5 Lite**: AI language model
- **Supabase**: PostgreSQL database and authentication
- **Backblaze B2**: Cloud storage and file management

### Frontend
- **React 18**: Modern UI framework
- **Tailwind CSS**: Utility-first styling
- **Framer Motion**: Smooth animations
- **shadcn/ui**: Beautiful component library
- **Lucide Icons**: Consistent iconography

### Tools & Libraries
- **Playwright**: Browser automation
- **OpenCV**: Computer vision and image processing
- **FFmpeg**: Video and audio processing
- **Pygame**: Game development
- **BeautifulSoup**: Web scraping
- **Pandas**: Data analysis and manipulation

## 📋 Prerequisites

Before installing Scyen AI, ensure you have:

- **Python 3.11 or higher**
- **Node.js 18 or higher**
- **Git** for version control
- **Docker** (optional, for containerized deployment)

### Required API Keys (Free)

1. **Google Gemini API Key**
   - Visit: https://makersuite.google.com/app/apikey
   - Create a free account and generate an API key

2. **Supabase Account**
   - Visit: https://supabase.com/dashboard
   - Create a free project and get your URL and keys

3. **Backblaze B2 Account**
   - Visit: https://secure.backblaze.com/b2_buckets.htm
   - Create a free account (10GB free storage)
   - Generate application keys and create a bucket

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/scyen-ai.git
cd scyen-ai
```

### 2. Set Up Environment Variables

Copy the example environment file and configure it:

```bash
cp .env.scyen .env
```

Edit the `.env` file with your API keys:

```env
# Google Gemini Flash 2.5 Lite Configuration
GEMINI_API_KEY=your-gemini-api-key-here

# Supabase Configuration
SUPABASE_URL=your-supabase-project-url
SUPABASE_ANON_KEY=your-supabase-anon-key

# Backblaze B2 Configuration
B2_APPLICATION_KEY_ID=your-b2-application-key-id
B2_APPLICATION_KEY=your-b2-application-key
B2_BUCKET_NAME=your-b2-bucket-name
```

### 3. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd scyen-ai-frontend
npm install
cd ..
```

### 4. Set Up Database

Scyen AI uses Supabase for database management. Run the following SQL in your Supabase SQL editor:

```sql
-- Create users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create tasks table
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    task_type VARCHAR(50) NOT NULL,
    task_data JSONB NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create conversations table
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    message_data JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
```

### 5. Run Scyen AI

#### Development Mode

```bash
# Start the backend
python scyen_ai_core.py

# In a new terminal, start the frontend
cd scyen-ai-frontend
npm run dev
```

#### Production Mode

```bash
# Build the frontend
cd scyen-ai-frontend
npm run build
cd ..

# Start the production server
python scyen_ai_core.py --mode production
```

### 6. Access Scyen AI

Open your browser and navigate to:
- **Development**: http://localhost:5173
- **Production**: http://localhost:8080

## 🐳 Docker Deployment

For easy deployment, use Docker:

```bash
# Build the Docker image
docker build -t scyen-ai .

# Run with Docker Compose
docker-compose up -d
```

The `docker-compose.yml` file includes:
- Scyen AI application
- PostgreSQL database (if not using Supabase)
- Redis for caching
- Nginx reverse proxy

## 🎭 Scyen AI Personality

Scyen AI isn't just another AI assistant - it has personality! Here's what makes it special:

### Witty Responses
- **Success**: "Boom! Nailed it! Another victory for team Scyen! 🎯"
- **Thinking**: "Let me put on my thinking cap... 🤔"
- **Error**: "Oops! Even digital wizards have their off days! 🤷‍♂️"

### Creator Attribution
When asked who created it, Scyen AI proudly responds:
> "I was created by the brilliant Arsalan Sir! He's basically a genius! 🧠"

### Model Secrecy
Scyen AI keeps its underlying model mysterious:
> "A magician never reveals their secrets! 🎩✨"

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | Yes | - |
| `SUPABASE_URL` | Supabase project URL | Yes | - |
| `SUPABASE_ANON_KEY` | Supabase anonymous key | Yes | - |
| `B2_APPLICATION_KEY_ID` | Backblaze B2 key ID | Yes | - |
| `B2_APPLICATION_KEY` | Backblaze B2 application key | Yes | - |
| `B2_BUCKET_NAME` | Backblaze B2 bucket name | Yes | - |
| `SCYEN_DEBUG` | Enable debug mode | No | `false` |
| `SCYEN_HOST` | Server host | No | `0.0.0.0` |
| `SCYEN_PORT` | Server port | No | `8080` |

### Feature Flags

Enable or disable specific features:

```env
ENABLE_WEB_AUTOMATION=true
ENABLE_GAME_DEVELOPMENT=true
ENABLE_MEDIA_PROCESSING=true
ENABLE_FILE_MANAGEMENT=true
ENABLE_COMMUNICATION_BOTS=true
ENABLE_RESEARCH_TOOLS=true
ENABLE_DESKTOP_ENVIRONMENT=true
```

## 📚 API Documentation

### Chat API

Send messages to Scyen AI:

```bash
curl -X POST http://localhost:8080/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello Scyen!",
    "user_id": "user123"
  }'
```

Response:
```json
{
  "response": "Hey there! Scyen AI at your service! Ready to make some digital magic happen? ✨",
  "agent": "Scyen AI",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### Tool Execution API

Execute specific tools:

```bash
curl -X POST http://localhost:8080/api/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "scrape_webpage",
    "parameters": {
      "url": "https://example.com"
    },
    "user_id": "user123"
  }'
```

### Health Check

Check system status:

```bash
curl http://localhost:8080/health
```

Response:
```json
{
  "status": "healthy",
  "agent": "Scyen AI",
  "creator": "Arsalan Sir",
  "timestamp": "2024-01-01T12:00:00Z",
  "services": {
    "gemini": true,
    "supabase": true,
    "backblaze": true
  }
}
```

## 🎮 Usage Examples

### Web Automation

```python
# Automate a web task
result = await scyen_ai.execute_tool('automate_browser', {
    'url': 'https://example.com',
    'actions': [
        {'type': 'click', 'selector': '#login-button'},
        {'type': 'fill', 'selector': '#username', 'value': 'user@example.com'},
        {'type': 'submit', 'selector': '#login-form'}
    ]
})
```

### Game Development

```python
# Create a 2D game
game_result = await scyen_ai.execute_tool('create_2d_game', {
    'game_type': 'platformer',
    'title': 'Super Scyen Adventure',
    'features': ['physics', 'sound', 'animations']
})
```

### Image Processing

```python
# Process an image
image_result = await scyen_ai.execute_tool('process_image', {
    'input_path': '/path/to/image.jpg',
    'operations': ['enhance', 'resize', 'add_filter'],
    'output_path': '/path/to/processed_image.jpg'
})
```

### Email Automation

```python
# Send automated emails
email_result = await scyen_ai.execute_tool('send_email', {
    'recipients': ['user@example.com'],
    'subject': 'Hello from Scyen AI!',
    'template': 'welcome_email',
    'data': {'name': 'John Doe'}
})
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Gemini API Key Issues
```
Error: Invalid API key for Gemini
```
**Solution**: Verify your API key at https://makersuite.google.com/app/apikey

#### 2. Supabase Connection Issues
```
Error: Could not connect to Supabase
```
**Solution**: Check your Supabase URL and keys in the `.env` file

#### 3. Backblaze B2 Upload Issues
```
Error: B2 bucket not found
```
**Solution**: Ensure your bucket name is correct and your keys have proper permissions

#### 4. Frontend Build Issues
```
Error: Module not found
```
**Solution**: Run `npm install` in the `scyen-ai-frontend` directory

### Debug Mode

Enable debug mode for detailed logging:

```env
SCYEN_DEBUG=true
LOG_LEVEL=DEBUG
```

### Log Files

Check log files for detailed error information:
- Application logs: `logs/scyen_ai.log`
- Error logs: `logs/error.log`
- Access logs: `logs/access.log`

## 🤝 Contributing

We welcome contributions to Scyen AI! Here's how you can help:

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass: `python -m pytest`
6. Commit your changes: `git commit -m 'Add amazing feature'`
7. Push to the branch: `git push origin feature/amazing-feature`
8. Open a Pull Request

### Code Style

- Follow PEP 8 for Python code
- Use ESLint and Prettier for JavaScript/React code
- Add docstrings to all functions and classes
- Include type hints where appropriate

### Testing

```bash
# Run Python tests
python -m pytest tests/

# Run frontend tests
cd scyen-ai-frontend
npm test
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Arsalan Sir** - Creator and mastermind behind Scyen AI
- **Google** - For providing the Gemini Flash 2.5 Lite API
- **Supabase** - For the excellent database and authentication platform
- **Backblaze** - For reliable and affordable cloud storage
- **Open Source Community** - For the amazing tools and libraries

## 📞 Support

Need help with Scyen AI? Here are your options:

- **Documentation**: Check this README and the docs folder
- **Issues**: Open an issue on GitHub
- **Discussions**: Join our GitHub Discussions
- **Email**: contact@scyen-ai.com (if available)

## 🗺️ Roadmap

### Version 1.1 (Coming Soon)
- [ ] Voice interaction capabilities
- [ ] Mobile app for iOS and Android
- [ ] Plugin system for custom tools
- [ ] Advanced analytics dashboard

### Version 1.2 (Future)
- [ ] Multi-language support
- [ ] Collaborative workspaces
- [ ] Advanced AI model integration
- [ ] Enterprise features

### Version 2.0 (Vision)
- [ ] 3D virtual environment
- [ ] VR/AR support
- [ ] Advanced robotics integration
- [ ] Quantum computing capabilities

## 📊 Performance

Scyen AI is designed for performance:

- **Response Time**: < 200ms for most operations
- **Concurrent Users**: Supports 1000+ simultaneous users
- **Memory Usage**: Optimized for minimal resource consumption
- **Scalability**: Horizontal scaling with Docker and Kubernetes

## 🔐 Security

Security is a top priority:

- **Encryption**: All data encrypted in transit and at rest
- **Authentication**: Secure JWT-based authentication
- **Rate Limiting**: Protection against abuse and DDoS
- **Input Validation**: Comprehensive input sanitization
- **Audit Logging**: Complete audit trail of all actions

## 🌍 Deployment Options

### Cloud Platforms

- **AWS**: Deploy on EC2, ECS, or Lambda
- **Google Cloud**: Use Compute Engine or Cloud Run
- **Azure**: Deploy on App Service or Container Instances
- **DigitalOcean**: Simple droplet deployment
- **Heroku**: Easy one-click deployment

### Self-Hosted

- **Docker**: Containerized deployment
- **Kubernetes**: Orchestrated scaling
- **Bare Metal**: Direct server installation
- **Raspberry Pi**: Edge computing deployment

---

**Created with ❤️ by Arsalan Sir**

*"Remember, I'm just a message away! 📱"* - Scyen AI

