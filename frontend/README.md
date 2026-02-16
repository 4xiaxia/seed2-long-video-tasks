# Video Clipper Frontend

A production-ready Next.js 14 frontend application for the "Long Video to Short Video" AI-powered platform.

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand (client state) + TanStack Query (server state)
- **UI Components**: Radix UI + Custom Components
- **Icons**: Lucide React
- **API Client**: Axios
- **WebSocket**: Native WebSocket API

## Project Structure

```
frontend/
├── src/
│   ├── app/                      # Next.js App Router pages
│   │   ├── (auth)/              # Authentication pages group
│   │   │   ├── login/           # Login page
│   │   │   ├── register/        # Registration page
│   │   │   └── layout.tsx       # Auth layout
│   │   ├── (dashboard)/         # Dashboard pages group
│   │   │   ├── page.tsx         # Dashboard home
│   │   │   ├── projects/        # Projects list & detail
│   │   │   │   ├── page.tsx     # Projects list
│   │   │   │   └── [id]/        # Individual project pages
│   │   │   │       ├── page.tsx         # Project detail
│   │   │   │       ├── analysis/        # Video analysis
│   │   │   │       ├── scripts/         # Script management
│   │   │   │       ├── editor/          # Timeline editor
│   │   │   │       └── export/          # Export manager
│   │   │   ├── upload/          # Video upload wizard
│   │   │   ├── settings/        # User settings
│   │   │   └── layout.tsx       # Dashboard layout
│   │   ├── page.tsx             # Landing page
│   │   ├── layout.tsx           # Root layout
│   │   ├── providers.tsx        # App providers
│   │   └── globals.css          # Global styles
│   ├── components/              # React components
│   │   ├── ui/                  # Base UI components
│   │   │   ├── button.tsx
│   │   │   ├── input.tsx
│   │   │   ├── card.tsx
│   │   │   ├── badge.tsx
│   │   │   ├── progress.tsx
│   │   │   ├── textarea.tsx
│   │   │   ├── skeleton.tsx
│   │   │   └── separator.tsx
│   │   └── layout/              # Layout components
│   │       ├── sidebar.tsx      # Main navigation sidebar
│   │       └── header.tsx       # Top header with user menu
│   ├── hooks/                   # Custom React hooks
│   │   ├── useAuth.ts          # Authentication hook
│   │   ├── useProjects.ts      # Projects CRUD operations
│   │   ├── useVideo.ts         # Video upload & processing
│   │   ├── useWebSocket.ts     # WebSocket management
│   │   ├── useTimeline.ts      # Timeline editor state
│   │   └── useExport.ts        # Export operations
│   ├── stores/                  # Zustand state stores
│   │   ├── authStore.ts        # Authentication state
│   │   ├── projectStore.ts     # Current project state
│   │   └── timelineStore.ts    # Timeline editor state
│   ├── lib/                     # Utilities and clients
│   │   ├── api.ts              # API client with interceptors
│   │   ├── websocket.ts        # WebSocket client
│   │   ├── utils.ts            # Utility functions
│   │   └── cn.ts               # className utility
│   └── types/                   # TypeScript type definitions
│       └── index.ts            # All type definitions
├── public/                      # Static assets
├── .env.example                 # Environment variables template
├── Dockerfile                   # Production Docker image
├── next.config.js              # Next.js configuration
├── tailwind.config.ts          # Tailwind CSS configuration
├── tsconfig.json               # TypeScript configuration
├── postcss.config.js           # PostCSS configuration
└── package.json                # Dependencies and scripts
```

## Features Implemented

### Authentication
- **Login Page**: Email/password authentication with error handling
- **Register Page**: User registration with validation
- **Auth Store**: Zustand store for authentication state
- **Protected Routes**: Automatic redirect for unauthenticated users
- **Token Management**: Auto-refresh tokens with interceptors

### Dashboard
- **Overview**: Stats cards showing project counts and status
- **Recent Projects**: Quick access to recent work
- **Responsive Layout**: Sidebar navigation + top header
- **WebSocket Integration**: Real-time updates for processing status

### Project Management
- **Project List**: Grid view with search functionality
- **Project Detail**: Comprehensive project overview with action cards
- **Status Tracking**: Visual status indicators and progress bars
- **Video Information**: Display video metadata, dimensions, duration

### Video Upload
- **Drag & Drop**: Intuitive file upload interface
- **Progress Tracking**: Real-time upload progress bar
- **File Validation**: Type and size validation
- **Project Creation**: Combined project + video upload flow

### Video Analysis
- **Scene Detection**: Display AI-detected scenes with timestamps
- **Key Moments**: Highlight important moments with confidence scores
- **Transcript**: View full video transcript with timestamps
- **Visual Insights**: Color-coded scene types and moment categories

### Script Management
- **Script Generation**: Generate platform-optimized scripts
- **Multiple Platforms**: TikTok, Instagram, YouTube Shorts support
- **Hook Variations**: Multiple hook options for engagement
- **Script Editor**: Edit and customize generated scripts

### Timeline Editor
- **Video Preview**: Player with timeline scrubbing
- **Multi-track Timeline**: Separate tracks for video, audio, text
- **Playback Controls**: Play, pause, seek functionality
- **Zoom Controls**: Timeline zoom in/out
- **Clip Management**: Add, move, trim clips on timeline

### Export System
- **Platform Profiles**: Pre-configured export settings
- **Export Queue**: Track multiple export jobs
- **Progress Monitoring**: Real-time export progress
- **Download Links**: Direct download of exported videos

### Settings
- **Profile Management**: Update user information
- **Password Change**: Secure password update
- **Account Actions**: Delete account (danger zone)

## Design System

### Color Palette
```css
/* Primary Colors */
--background: #0F172A (slate-900)
--foreground: #F8FAFC (slate-50)
--primary: #6366F1 (indigo-500)
--primary-foreground: #1E293B (slate-800)

/* Secondary Colors */
--secondary: #334155 (slate-700)
--accent: #334155 (slate-700)
--muted: #64748B (slate-500)

/* Status Colors */
--success: #10B981 (green-500)
--warning: #F59E0B (yellow-500)
--error: #EF4444 (red-500)
--info: #3B82F6 (blue-500)
```

### Typography
- **Font**: Inter (Google Fonts)
- **Headings**: Bold, larger sizes (text-3xl, text-2xl, text-xl)
- **Body**: Regular weight, text-sm/text-base
- **Captions**: text-xs/text-sm with muted color

### Components
- **Cards**: Rounded corners, subtle shadows, border
- **Buttons**: Multiple variants (default, outline, ghost, destructive)
- **Inputs**: Consistent styling with focus states
- **Badges**: Color-coded status indicators
- **Progress Bars**: Animated progress with smooth transitions

## API Integration

### Endpoints Used
```typescript
// Authentication
POST /api/v1/auth/login
POST /api/v1/auth/register
POST /api/v1/auth/logout
GET  /api/v1/auth/me
POST /api/v1/auth/refresh

// Projects
GET    /api/v1/projects
POST   /api/v1/projects
GET    /api/v1/projects/:id
PATCH  /api/v1/projects/:id
DELETE /api/v1/projects/:id

// Videos
POST   /api/v1/projects/:id/videos (multipart/form-data)
GET    /api/v1/projects/:id/videos/:videoId
DELETE /api/v1/projects/:id/videos/:videoId

// Analysis
GET  /api/v1/projects/:id/videos/:videoId/analysis
POST /api/v1/projects/:id/videos/:videoId/analyze

// Scripts
GET    /api/v1/projects/:id/scripts
POST   /api/v1/projects/:id/scripts
GET    /api/v1/projects/:id/scripts/:scriptId
PATCH  /api/v1/projects/:id/scripts/:scriptId
DELETE /api/v1/projects/:id/scripts/:scriptId

// Export
GET  /api/v1/export/profiles
POST /api/v1/projects/:id/compositions/:compositionId/export
GET  /api/v1/projects/:id/exports
GET  /api/v1/projects/:id/exports/:exportId
```

### WebSocket Events
```typescript
// Real-time updates
UPLOAD_PROGRESS      - Video upload progress
PROCESSING_PROGRESS  - Video processing status
ANALYSIS_PROGRESS    - Analysis progress
GENERATION_PROGRESS  - Script generation
EXPORT_PROGRESS      - Export job progress
PROJECT_UPDATED      - Project state changes
ERROR                - Error notifications
```

## State Management

### Zustand Stores

#### Auth Store
```typescript
{
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
  login: (email, password) => Promise<void>
  register: (email, password, name) => Promise<void>
  logout: () => Promise<void>
  checkAuth: () => Promise<void>
}
```

#### Project Store
```typescript
{
  currentProject: Project | null
  currentVideo: Video | null
  currentAnalysis: VideoAnalysis | null
  currentScripts: Script[]
  isLoading: boolean
  // ... methods for updating state
}
```

#### Timeline Store
```typescript
{
  timeline: Timeline | null
  playhead: number
  isPlaying: boolean
  zoom: number
  selectedClipId: string | null
  selectedTrackId: string | null
  // ... methods for timeline manipulation
}
```

### TanStack Query
Used for server state management with automatic caching, refetching, and optimistic updates.

## Getting Started

### Prerequisites
- Node.js 20+
- npm or yarn

### Installation

1. **Install dependencies**:
```bash
cd frontend
npm install
```

2. **Configure environment**:
```bash
cp .env.example .env.local
```

Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

3. **Run development server**:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### Development Scripts

```bash
npm run dev          # Start development server
npm run build        # Build for production
npm run start        # Start production server
npm run lint         # Run ESLint
npm run type-check   # Run TypeScript compiler check
```

## Docker Deployment

### Build Docker image:
```bash
docker build -t video-clipper-frontend .
```

### Run container:
```bash
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=http://api.example.com \
  -e NEXT_PUBLIC_WS_URL=ws://api.example.com \
  video-clipper-frontend
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |
| `NEXT_PUBLIC_WS_URL` | WebSocket server URL | `ws://localhost:8000` |
| `NEXT_PUBLIC_APP_NAME` | Application name | `Video Clipper` |
| `NEXT_PUBLIC_MAX_FILE_SIZE` | Max upload size (bytes) | `5368709120` (5GB) |

## Key Features & Implementation Notes

### File Upload
- Uses `FormData` for multipart upload
- Progress tracking via Axios `onUploadProgress`
- Drag-and-drop support with visual feedback
- File type and size validation

### Real-time Updates
- WebSocket connection established on auth
- Automatic reconnection with exponential backoff
- Event-based subscription system
- Type-safe event handlers

### Timeline Editor
- State managed in Zustand store
- Clip manipulation (add, move, trim, delete)
- Multi-track support (video, audio, text, overlay)
- Zoom and playhead controls

### Responsive Design
- Desktop-first approach
- Breakpoints: sm (640px), md (768px), lg (1024px), xl (1280px)
- Grid layouts with Tailwind Grid
- Mobile-friendly navigation

### Error Handling
- API error interceptors
- Toast notifications for user feedback
- Form validation with error messages
- Graceful degradation

### Loading States
- Skeleton loaders for content
- Progress bars for uploads/processing
- Spinner for full-page loading
- Optimistic UI updates

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Performance Optimizations

- Server Components by default (Next.js 14)
- Client Components only where needed
- Image optimization with Next.js Image
- Code splitting and lazy loading
- React Query caching
- Debounced search inputs

## Security

- HTTP-only cookies for refresh tokens (recommended)
- CSRF protection
- XSS prevention via React
- Input sanitization
- Secure headers (Next.js config)

## Future Enhancements

- [ ] Advanced timeline features (effects, transitions)
- [ ] Real-time collaboration
- [ ] Video preview player with controls
- [ ] Asset library with search
- [ ] Template system
- [ ] Keyboard shortcuts
- [ ] Batch operations
- [ ] Export presets management
- [ ] Analytics dashboard
- [ ] Mobile app (React Native)

## Contributing

1. Follow TypeScript strict mode
2. Use ESLint and Prettier
3. Write meaningful commit messages
4. Add types for all props and functions
5. Keep components small and focused
6. Use semantic HTML
7. Ensure accessibility (ARIA labels)

## License

Proprietary - All rights reserved

## Support

For issues or questions, contact the development team.
