# Quick Reference Guide

## Installation & Setup

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Visit: `http://localhost:3000`

## Environment Variables

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

## Project Structure

```
src/
├── app/              # Pages (Next.js App Router)
├── components/       # React components
├── hooks/           # Custom hooks
├── stores/          # Zustand stores
├── lib/             # API client, utils
└── types/           # TypeScript types
```

## Common Tasks

### Creating a New Page
```typescript
// src/app/(dashboard)/new-page/page.tsx
'use client';

export default function NewPage() {
  return <div>Content</div>;
}
```

### Using API
```typescript
import { api } from '@/lib/api';

const data = await api.getProject('project-id');
```

### Using Hooks
```typescript
import { useProjects } from '@/hooks/useProjects';

const { projects, isLoading } = useProjects();
```

### State Management
```typescript
import { useAuthStore } from '@/stores/authStore';

const { user, login } = useAuthStore();
```

### WebSocket Events
```typescript
import { useWebSocketEvent } from '@/hooks/useWebSocket';

useWebSocketEvent('UPLOAD_PROGRESS', (payload) => {
  console.log(payload);
});
```

## Component Examples

### Button
```typescript
import { Button } from '@/components/ui/button';

<Button variant="default" size="lg">Click me</Button>
```

### Card
```typescript
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

<Card>
  <CardHeader>
    <CardTitle>Title</CardTitle>
  </CardHeader>
  <CardContent>Content</CardContent>
</Card>
```

### Input
```typescript
import { Input } from '@/components/ui/input';

<Input
  placeholder="Enter text"
  value={value}
  onChange={(e) => setValue(e.target.value)}
/>
```

## Styling

### Tailwind Classes
```typescript
<div className="bg-slate-900 text-white p-4 rounded-lg">
  <h1 className="text-3xl font-bold mb-4">Title</h1>
  <p className="text-slate-400">Description</p>
</div>
```

### Responsive Design
```typescript
<div className="w-full md:w-1/2 lg:w-1/3">
  Responsive content
</div>
```

### Custom Utility
```typescript
import { cn } from '@/lib/cn';

<div className={cn('base-class', condition && 'conditional-class')}>
```

## Utilities

### Format Time
```typescript
import { formatTime } from '@/lib/utils';

formatTime(125.5); // "2:05.50"
```

### Format File Size
```typescript
import { formatFileSize } from '@/lib/utils';

formatFileSize(1024 * 1024); // "1 MB"
```

### Format Date
```typescript
import { formatRelativeTime } from '@/lib/utils';

formatRelativeTime(new Date()); // "Just now"
```

## Scripts

```bash
npm run dev          # Development server
npm run build        # Production build
npm run start        # Production server
npm run lint         # ESLint
npm run type-check   # TypeScript check
```

## API Endpoints

```typescript
// Auth
api.login({ email, password })
api.register({ email, password, name })
api.logout()
api.getCurrentUser()

// Projects
api.getProjects()
api.getProject(id)
api.createProject({ name, description })
api.updateProject(id, data)
api.deleteProject(id)

// Videos
api.uploadVideo(projectId, file, onProgress)
api.getVideo(projectId, videoId)
api.deleteVideo(projectId, videoId)

// Analysis
api.getVideoAnalysis(projectId, videoId)
api.triggerVideoAnalysis(projectId, videoId)

// Scripts
api.getScripts(projectId)
api.generateScript(projectId, options)

// Export
api.getExportProfiles()
api.createExportJob(projectId, compositionId, profileId)
api.getExportJob(projectId, exportJobId)
```

## Routing

```
/                           # Landing page
/login                      # Login page
/register                   # Register page
/dashboard                  # Dashboard home
/dashboard/projects         # Projects list
/dashboard/upload           # Upload wizard
/dashboard/settings         # User settings
/dashboard/projects/:id     # Project detail
  /analysis                 # Video analysis
  /scripts                  # Scripts
  /editor                   # Timeline editor
  /export                   # Export manager
```

## Type Definitions

All types are in `/src/types/index.ts`:
- User, Project, Video
- VideoAnalysis, Scene, KeyMoment
- Script, Hook
- Timeline, Track, Clip
- ExportJob, ExportProfile
- And 50+ more...

## Troubleshooting

### Port in use
```bash
npx kill-port 3000
```

### Clear cache
```bash
rm -rf node_modules .next
npm install
```

### API not connecting
1. Check backend is running
2. Verify .env.local URLs
3. Check browser console

## Documentation

- **README.md** - Complete project documentation
- **SETUP.md** - Detailed setup guide
- **PROJECT_OVERVIEW.md** - Architecture & patterns
- **FILES.md** - Complete file listing

## Keyboard Shortcuts (Ready)

Implement these in your components:
- Space - Play/Pause
- Left/Right - Seek -/+ 5s
- J/L - Seek -/+ 10s
- +/- - Zoom in/out
- Delete - Delete selected

## Docker

Build:
```bash
docker build -t video-clipper-frontend .
```

Run:
```bash
docker run -p 3000:3000 video-clipper-frontend
```

## Production Checklist

- [ ] Configure environment variables
- [ ] Test all features
- [ ] Run `npm run build`
- [ ] Test production build locally
- [ ] Deploy to hosting
- [ ] Configure domain
- [ ] Set up SSL
- [ ] Monitor errors

## Quick Links

- Next.js Docs: https://nextjs.org/docs
- Tailwind Docs: https://tailwindcss.com/docs
- TanStack Query: https://tanstack.com/query/latest
- Radix UI: https://www.radix-ui.com/docs

---

**Need Help?** Check the full documentation in README.md
