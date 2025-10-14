# Story Architect - AI-Powered Story Management Platform

A comprehensive, self-hostable web application for authors that integrates world-building, character management, timelines, and AI creativity into one modular system.

## 🌟 Features

### Core Functionality
- **Character Management**: Create and manage characters with relationships, personality traits, and evolution tracking
- **Event Timeline**: Build complex timelines with relative and absolute time relationships
- **Plot Management**: Organize main and subplots with thematic tags and color coding
- **World Building**: Manage places and locations with interactive world maps
- **Chapter Management**: Organize chapters and subsections with word count tracking

### AI Integration
- **Graceful Degradation**: Works fully offline, seamlessly enables AI features when available
- **Multiple AI Providers**: Support for OpenAI, Anthropic, LocalAI, and Ollama
- **Semantic Search**: pgvector-powered similarity search across story content
- **AI Writing Assistance**: Generate, expand, and analyze story content
- **Continuity Checking**: Detect contradictions and suggest fixes

### Advanced Features
- **Interactive Timeline**: Zoomable, draggable timeline with multi-plot overlays
- **Relationship Graphs**: Visual representation of character relationships
- **Sentiment Analysis**: Track emotional tone across chapters and character arcs
- **What-If Scenarios**: Simulate alternate storylines and compare impacts
- **World Map Visualization**: Interactive maps with event and place markers
- **Real-time Collaboration**: WebSocket-based real-time updates

## 🏗️ Architecture

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL with pgvector and TimescaleDB extensions
- **AI Integration**: Modular plugin system with graceful degradation
- **API**: REST + WebSocket for real-time sync
- **Storage**: File system for drafts, exports, and media

### Frontend
- **Framework**: Next.js with React
- **Styling**: Tailwind CSS
- **State Management**: React Query
- **Real-time**: WebSocket integration
- **Responsive**: Works on desktop, tablet, and mobile

### Deployment
- **Containerization**: Docker Compose setup
- **Self-hostable**: Runs on local/home servers or cloud
- **Scalable**: Supports multiple users and large stories

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Git
- Python 3.11+ (for development)
- Node.js 18+ (for development)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd story-architect
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   # Set your AI API keys for AI features
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/api/docs

### Optional: Local AI Setup

To enable local AI features, uncomment the LocalAI service in `docker-compose.yml`:

```yaml
localai:
  image: localai/localai:latest
  ports:
    - "8080:8080"
  volumes:
    - localai_data:/models
  profiles:
    - localai
```

Then start with:
```bash
docker-compose --profile localai up -d
```

## 📚 Usage

### Getting Started
1. **Create Characters**: Start by adding your main characters with descriptions and traits
2. **Build Your World**: Add places and locations to your story world
3. **Create Plots**: Organize your story into main and subplots
4. **Add Events**: Build your timeline with key story events
5. **Write Chapters**: Organize your story into chapters and subsections

### AI Features
- **Character Development**: Get AI suggestions for personality traits and motivations
- **Plot Development**: Receive AI assistance with plot structure and pacing
- **Continuity Checking**: Automatically detect timeline and character inconsistencies
- **Writing Assistance**: Generate and expand scenes based on your outlines

### Advanced Features
- **Timeline Management**: Use the interactive timeline to visualize story progression
- **Relationship Tracking**: Monitor how character relationships evolve over time
- **World Map**: Visualize your story world with interactive maps
- **What-If Scenarios**: Experiment with alternate storylines

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://story_user:story_password@localhost:5432/story_architect` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `OPENAI_API_KEY` | OpenAI API key | None |
| `ANTHROPIC_API_KEY` | Anthropic API key | None |
| `LOCALAI_URL` | LocalAI server URL | None |
| `AI_PROVIDER` | AI provider to use | `openai` |

### AI Provider Setup

#### OpenAI
1. Get an API key from [OpenAI](https://platform.openai.com/)
2. Set `OPENAI_API_KEY` in your `.env` file
3. Set `AI_PROVIDER=openai`

#### Anthropic
1. Get an API key from [Anthropic](https://console.anthropic.com/)
2. Set `ANTHROPIC_API_KEY` in your `.env` file
3. Set `AI_PROVIDER=anthropic`

#### LocalAI
1. Start LocalAI service (included in docker-compose.yml)
2. Set `LOCALAI_URL=http://localhost:8080` in your `.env` file
3. Set `AI_PROVIDER=localai`

## 📖 API Documentation

The API documentation is available at `http://localhost:8000/api/docs` when the application is running.

### Key Endpoints

- `GET /api/v1/characters` - List characters
- `POST /api/v1/characters` - Create character
- `GET /api/v1/events` - List events
- `POST /api/v1/events` - Create event
- `GET /api/v1/timeline` - Get timeline data
- `POST /api/v1/search/semantic` - Semantic search
- `POST /api/v1/ai/generate-text` - Generate text with AI

## 🛠️ Development

### Backend Development

1. **Install dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set up database**
   ```bash
   # Start PostgreSQL with TimescaleDB and pgvector
   docker-compose up postgres -d
   
   # Run migrations
   alembic upgrade head
   ```

3. **Run the server**
   ```bash
   uvicorn main:app --reload
   ```

### Frontend Development

1. **Install dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Run the development server**
   ```bash
   npm run dev
   ```

### Database Schema

The application uses PostgreSQL with the following key tables:
- `characters` - Character information and traits
- `events` - Story events with temporal relationships
- `chapters` - Chapter and subsection organization
- `plots` - Plot and subplot management
- `places` - World locations and geography
- `entity_embeddings` - Semantic search vectors
- `sentiment_analysis` - Emotional tone tracking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Frontend powered by [Next.js](https://nextjs.org/)
- Database powered by [PostgreSQL](https://www.postgresql.org/) with [TimescaleDB](https://www.timescale.com/) and [pgvector](https://github.com/pgvector/pgvector)
- AI integration with [OpenAI](https://openai.com/), [Anthropic](https://www.anthropic.com/), and [LocalAI](https://localai.io/)

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation at `/api/docs`
- Review the configuration options in `.env.example`

---

**Story Architect** - Where stories come to life with the power of AI and careful organization.