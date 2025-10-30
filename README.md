# TodoApp - Production-Ready Todo List Application

A modern, full-stack todo list application built with FastAPI (Python) and React (TypeScript). Features a clean UI, SQLite database for persistence, and Docker support for easy deployment.

## Features

- **Full CRUD Operations**: Create, read, update, and delete todos
- **Mark as Complete**: Toggle todo completion status
- **Inline Editing**: Edit todos directly in the list
- **Persistent Storage**: SQLite database for data persistence
- **Modern UI**: Built with Chakra UI and React Icons
- **Error Handling**: Comprehensive error handling on both frontend and backend
- **Loading States**: User-friendly loading indicators
- **Docker Support**: Ready for containerized deployment
- **Environment Configuration**: Easy configuration through environment variables

## Tech Stack

### Backend
- **FastAPI**: Modern, fast Python web framework
- **SQLite**: Lightweight, serverless database
- **Uvicorn**: ASGI server
- **Pydantic**: Data validation

### Frontend
- **React 19**: Modern UI library
- **TypeScript**: Type-safe JavaScript
- **Vite**: Fast build tool
- **Chakra UI**: Component library
- **React Icons**: Icon library

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (for containerized deployment)

### Local Development

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (optional)
cp .env.example .env

# Run the server
python main.py
```

Backend will be available at `http://localhost:8000`
API documentation at `http://localhost:8000/docs`

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file (optional)
cp .env.example .env

# Run the development server
npm run dev
```

Frontend will be available at `http://localhost:5173`

## Docker Deployment

The easiest way to deploy the application:

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

The application will be available at:
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000`

### Docker Services

- **backend**: FastAPI application with SQLite database
- **frontend**: React application served by Nginx

## Deployment Options

### 1. Docker Deployment (Recommended)

Use `docker-compose.yml` for quick deployment:

```bash
docker-compose up -d
```

### 2. Platform-Specific Deployments

#### Vercel (Frontend) + Railway (Backend)

**Backend on Railway:**
1. Create a new project on [Railway](https://railway.app)
2. Connect your GitHub repository
3. Set root directory to `backend`
4. Add environment variables:
   ```
   DATABASE_PATH=/data/todos.db
   ALLOWED_ORIGINS=https://your-frontend-domain.vercel.app
   PORT=8000
   ENVIRONMENT=production
   ```
5. Railway will automatically deploy using the Dockerfile

**Frontend on Vercel:**
1. Create a new project on [Vercel](https://vercel.com)
2. Connect your GitHub repository
3. Set root directory to `frontend`
4. Add environment variable:
   ```
   VITE_API_URL=https://your-backend.railway.app
   ```
5. Deploy

#### Render

**Backend:**
1. Create a new Web Service on [Render](https://render.com)
2. Connect your repository
3. Configure:
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python main.py`
4. Add environment variables (see Backend Environment Variables below)

**Frontend:**
1. Create a new Static Site on Render
2. Configure:
   - Root Directory: `frontend`
   - Build Command: `npm install && npm run build`
   - Publish Directory: `dist`
3. Add environment variable:
   ```
   VITE_API_URL=https://your-backend.onrender.com
   ```

#### Fly.io

Both frontend and backend can be deployed to Fly.io using the included Dockerfiles:

```bash
# Backend
cd backend
fly launch
fly deploy

# Frontend
cd frontend
fly launch
fly deploy
```

#### DigitalOcean App Platform

1. Create a new App
2. Add both backend and frontend components
3. Configure build and run commands
4. Set environment variables
5. Deploy

### 3. Traditional VPS Deployment

On any Linux server:

```bash
# Clone repository
git clone <your-repo-url>
cd todoApp

# Deploy with Docker
docker-compose up -d

# Or deploy manually
# Backend
cd backend
pip install -r requirements.txt
python main.py &

# Frontend
cd frontend
npm install
npm run build
# Serve dist/ with Nginx or any web server
```

## Environment Variables

### Backend

Create `backend/.env`:

```env
DATABASE_PATH=todos.db
ALLOWED_ORIGINS=*
HOST=0.0.0.0
PORT=8000
ENVIRONMENT=production
```

### Frontend

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

### API Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check endpoint
- `GET /todos` - Get all todos
- `GET /todos/{id}` - Get a specific todo
- `POST /todos` - Create a new todo
- `PUT /todos/{id}` - Update a todo
- `DELETE /todos/{id}` - Delete a todo

## Project Structure

```
todoApp/
├── backend/
│   ├── app/
│   │   ├── api.py           # FastAPI routes and models
│   │   ├── database.py      # SQLite database operations
│   │   └── __init__.py
│   ├── main.py              # Application entry point
│   ├── requirements.txt     # Python dependencies
│   ├── Dockerfile          # Backend Docker configuration
│   └── .env.example        # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.tsx   # App header
│   │   │   ├── Todos.tsx    # Main todo list component
│   │   │   └── AddTodo.tsx  # Add todo form
│   │   ├── App.tsx         # Root component
│   │   └── main.tsx        # Entry point
│   ├── package.json        # Node dependencies
│   ├── Dockerfile         # Frontend Docker configuration
│   ├── nginx.conf         # Nginx configuration
│   ├── vite.config.ts     # Vite configuration
│   └── .env.example       # Environment variables template
├── docker-compose.yml     # Docker Compose configuration
├── .gitignore            # Git ignore rules
└── README.md            # This file
```

## Development

### Backend Development

```bash
cd backend
python main.py
```

The server will auto-reload on code changes.

### Frontend Development

```bash
cd frontend
npm run dev
```

Vite provides hot module replacement for instant updates.

### Building for Production

**Frontend:**
```bash
cd frontend
npm run build
```

Build output will be in `frontend/dist/`

**Backend:**

Backend is ready for production as-is. Just set `ENVIRONMENT=production` in your `.env` file.

## Database

The application uses SQLite for data persistence. The database file (`todos.db`) is created automatically on first run.

- In development: stored in `backend/` directory
- In Docker: stored in named volume for persistence
- In production: configure `DATABASE_PATH` environment variable

## Security Features

- CORS configuration for cross-origin requests
- Input validation using Pydantic models
- SQL injection protection (parameterized queries)
- XSS protection headers in Nginx
- Environment-based configuration

## Monitoring

- Backend health check endpoint: `/health`
- Docker health checks configured
- Comprehensive error logging

## Troubleshooting

### Backend Issues

**Port already in use:**
```bash
# Change PORT in backend/.env
PORT=8001
```

**Database locked:**
```bash
# Remove database file and restart
rm backend/todos.db
```

### Frontend Issues

**API connection failed:**
- Verify backend is running
- Check `VITE_API_URL` in `.env`
- Check CORS configuration in backend

**Build errors:**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - feel free to use this project for personal or commercial purposes.

## Support

For issues, questions, or contributions, please open an issue on GitHub.

## Roadmap

Future enhancements:
- User authentication
- Todo categories/tags
- Due dates and reminders
- Search and filter functionality
- Dark mode toggle
- Multiple todo lists
- Drag and drop reordering
- Export/import todos

---

Built with ❤️ using FastAPI and React
