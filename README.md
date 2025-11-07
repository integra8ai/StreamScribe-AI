# StreamScribe AI

StreamScribe AI is an intelligent livestream processing system that automatically detects highlight moments, generates clips, and produces summaries from Twitch and YouTube streams using AI models.

## Features

- **Real-time livestream analysis** for Twitch and YouTube
- **Automatic speech-to-text transcription** using OpenAI Whisper
- **Emotion and excitement detection** from audio
- **Scene change detection** for video
- **Chat burst analysis** to identify active moments
- **Intelligent highlight scoring** using weighted combination of audio, video, and chat
- **Auto-clip generation** with customizable duration (15-45 seconds)
- **Automated summarization** with timeline generation
- **Discord integration** for posting summaries
- **Export functionality** for clips and captions
- **WebSocket-based real-time updates**

## Architecture

```mermaid
graph TD
    A[User] --> B[Next.js Dashboard]
    B --> C[FastAPI Backend]
    
    D[Twitch/YouTube API] --> E[Ingestor]
    E --> F[Redis Queue]
    
    F --> G[ASR Worker<br>openai/whisper-large-v3]
    F --> H[Audio Worker<br>ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition]
    F --> I[Vision Worker<br>facebook/detr-resnet-50-panoptic]
    F --> J[NLP Worker<br>facebook/bart-large-cnn]
    
    G --> K[Clipper Module<br>FFmpeg + Scoring]
    H --> K
    I --> K
    J --> K
    
    K --> L[Postgres DB<br>SQLModel]
    K --> M[MinIO/S3 Storage]
    
    C --> L
    C --> M
    C --> N[WebSocket<br>Real-time Updates]
    
    M --> O[Discord Webhook]
    
    L --> B
    N --> B
```

### Components

- **Ingestor**: Downloads stream segments and metadata
- **Workers**: Celery/RQ tasks for parallel processing
  - ASR Worker: Transcribes audio to text
  - Audio Worker: Detects emotions and excitement levels
  - Vision Worker: Identifies scene changes and objects
  - NLP Worker: Summarizes content and identifies highlights
- **Clipper**: Generates clips based on scoring algorithm
- **Storage**: Object storage for raw segments and processed clips
- **Dashboard**: Next.js interface for managing streams and viewing results

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 18+ (for local frontend development)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/streamscribe-ai.git
cd streamscribe-ai
```

2. Create environment file:
```bash
cp .env.template .env
```

3. Edit `.env` file with your API keys and configuration:
```
TWITCH_CLIENT_ID=your_twitch_client_id
TWITCH_CLIENT_SECRET=your_twitch_client_secret
HUGGING_FACE_TOKEN=your_hugging_face_token
DISCORD_WEBHOOK_URL=your_discord_webhook_url
```

4. Start with Docker Compose:
```bash
docker-compose up -d
```

This will start all necessary services including:
- FastAPI backend
- Celery workers
- Next.js frontend
- PostgreSQL database
- Redis for task queue
- MinIO for object storage

### Local Development

#### Backend

```bash
cd backend
pip install -r requirements.txt
python -m app.main
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Usage

1. Open the StreamScribe dashboard at `http://localhost:3000`
2. Add a Twitch or YouTube stream URL
3. Start processing the stream
4. View transcripts, clips, and summaries in real-time
5. Export clips with captions to share on social media
6. Post summaries to Discord with one click

## API Documentation

The FastAPI backend provides the following API endpoints:

- `POST /api/v1/streams` - Add a new stream
- `GET /api/v1/streams` - List all streams
- `GET /api/v1/streams/{stream_id}` - Get a stream by ID
- `PUT /api/v1/streams/{stream_id}` - Update a stream
- `DELETE /api/v1/streams/{stream_id}` - Delete a stream
- `POST /api/v1/streams/{stream_id}/process` - Start processing a stream
- `GET /api/v1/streams/{stream_id}/clips` - List clips for a stream
- `GET /api/v1/streams/{stream_id}/summary` - Get the summary for a stream
- `POST /api/v1/export/clip/{clip_id}` - Export a clip as MP4 with SRT
- `POST /api/v1/notify/discord/{stream_id}` - Post summary to Discord

## Development

### Adding New Models

To add a new AI model, create a new service in the `backend/app/services/ml` directory and register it with the processing pipeline.

### Customizing Clip Scoring

Modify the scoring weights in the `backend/app/services/ml/scoring_service.py` file:

```python
self.alpha = 0.4  # Audio excitement weight
self.beta = 0.3   # Chat burst weight
self.gamma = 0.3  # Scene change weight
```

## License

This project is licensed under the MIT License.