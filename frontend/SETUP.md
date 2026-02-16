# Frontend Setup Guide

Complete setup guide for the Video Clipper frontend application.

## Quick Start

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Visit `http://localhost:3000` to see the application.

## Detailed Setup

### 1. Install Dependencies

The project uses the following major dependencies:

```json
{
  "dependencies": {
    "next": "14.1.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "@tanstack/react-query": "^5.17.19",
    "zustand": "^4.4.7",
    "axios": "^1.6.5",
    "@radix-ui/*": "Various versions",
    "lucide-react": "^0.309.0",
    "tailwindcss": "^3.4.1"
  }
}
```

Install all dependencies:
```bash
npm install
```

If you encounter peer dependency issues:
```bash
npm install --legacy-peer-deps
```

### 2. Environment Configuration

Create `.env.local` from the example:
```bash
cp .env.example .env.local
```

Configure the following variables:

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# App Configuration
NEXT_PUBLIC_APP_NAME=Video Clipper
NEXT_PUBLIC_APP_URL=http://localhost:3000

# Feature Flags
NEXT_PUBLIC_ENABLE_ANALYTICS=false
NEXT_PUBLIC_ENABLE_NOTIFICATIONS=true

# Upload Configuration
NEXT_PUBLIC_MAX_FILE_SIZE=5368709120
NEXT_PUBLIC_ALLOWED_VIDEO_TYPES=video/mp4,video/quicktime,video/x-msvideo,video/x-matroska
```

### 3. Verify Backend Connection

Ensure the backend API is running at `http://localhost:8000` before starting the frontend.

Test API connection:
```bash
curl http://localhost:8000/api/v1/health
```

### 4. Run Development Server

Start the Next.js development server:
```bash
npm run dev
```

The application will be available at:
- Frontend: `http://localhost:3000`
- API: `http://localhost:8000`
- WebSocket: `ws://localhost:8000`

## Project Structure Overview

```
frontend/
├── src/
│   ├── app/              # Next.js 14 App Router
│   │   ├── (auth)/      # Auth pages (login, register)
│   │   ├── (dashboard)/ # Dashboard pages
│   │   ├── layout.tsx   # Root layout
│   │   └── page.tsx     # Landing page
│   ├── components/       # React components
│   │   ├── ui/          # Base UI components
│   │   └── layout/      # Layout components
│   ├── hooks/           # Custom React hooks
│   ├── stores/          # Zustand state stores
│   ├── lib/             # Utilities and clients
│   └── types/           # TypeScript types
├── public/              # Static assets
├── .env.example         # Environment template
├── next.config.js       # Next.js config
├── tailwind.config.ts   # Tailwind config
└── package.json         # Dependencies
```

## Available Scripts

### Development
```bash
npm run dev              # Start dev server with hot reload
npm run build           # Build production bundle
npm run start           # Start production server
```

### Code Quality
```bash
npm run lint            # Run ESLint
npm run type-check      # TypeScript type checking
```

### Testing (when implemented)
```bash
npm run test            # Run tests
npm run test:watch      # Run tests in watch mode
npm run test:coverage   # Generate coverage report
```

## Development Workflow

### 1. Creating New Pages

Create a new page in the appropriate route group:

```typescript
// src/app/(dashboard)/new-page/page.tsx
'use client';

import { Card } from '@/components/ui/card';

export default function NewPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">New Page</h1>
      <Card>
        {/* Your content */}
      </Card>
    </div>
  );
}
```

### 2. Creating New Components

Create components in `src/components/`:

```typescript
// src/components/my-component.tsx
'use client';

import { cn } from '@/lib/cn';

interface MyComponentProps {
  className?: string;
  children: React.ReactNode;
}

export function MyComponent({ className, children }: MyComponentProps) {
  return (
    <div className={cn('custom-class', className)}>
      {children}
    </div>
  );
}
```

### 3. Adding API Endpoints

Add new API methods to `src/lib/api.ts`:

```typescript
// In ApiClient class
async getNewResource(id: string): Promise<Resource> {
  const { data } = await this.client.get<ApiResponse<Resource>>(
    `/resources/${id}`
  );
  return data.data;
}
```

### 4. Creating Custom Hooks

Add hooks in `src/hooks/`:

```typescript
// src/hooks/useNewFeature.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';

export function useNewFeature(id: string) {
  const { data, isLoading, error } = useQuery({
    queryKey: ['feature', id],
    queryFn: () => api.getNewResource(id),
    enabled: !!id,
  });

  return { data, isLoading, error };
}
```

### 5. Adding to Zustand Store

Extend stores in `src/stores/`:

```typescript
// src/stores/featureStore.ts
import { create } from 'zustand';

interface FeatureState {
  value: string;
  setValue: (value: string) => void;
}

export const useFeatureStore = create<FeatureState>((set) => ({
  value: '',
  setValue: (value) => set({ value }),
}));
```

## Styling Guidelines

### Using Tailwind CSS

```typescript
// Basic styling
<div className="bg-slate-900 text-white p-4 rounded-lg">

// Responsive design
<div className="w-full md:w-1/2 lg:w-1/3">

// Hover states
<button className="hover:bg-indigo-600 transition-colors">

// Dark mode (always on)
<div className="bg-slate-800 border-slate-700">
```

### Using the cn() Utility

```typescript
import { cn } from '@/lib/cn';

<div className={cn(
  'base-class',
  condition && 'conditional-class',
  props.className
)}>
```

### Custom Classes

Add custom classes to `globals.css`:

```css
@layer utilities {
  .custom-utility {
    @apply bg-slate-900 text-white;
  }
}
```

## Common Development Tasks

### Adding a New Route

1. Create directory: `src/app/(dashboard)/new-route/`
2. Add `page.tsx`: Default export function component
3. Add `loading.tsx`: Loading skeleton (optional)
4. Add `error.tsx`: Error boundary (optional)

### Integrating WebSocket Events

```typescript
'use client';

import { useWebSocketEvent } from '@/hooks/useWebSocket';
import { WebSocketEventType } from '@/types';

export function Component() {
  useWebSocketEvent(
    WebSocketEventType.UPLOAD_PROGRESS,
    (payload) => {
      console.log('Upload progress:', payload);
    }
  );
}
```

### Handling Forms

```typescript
'use client';

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';

export function MyForm() {
  const [value, setValue] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    // Handle submission
  };

  return (
    <form onSubmit={handleSubmit}>
      <Input
        value={value}
        onChange={(e) => setValue(e.target.value)}
      />
      <Button type="submit">Submit</Button>
    </form>
  );
}
```

## Troubleshooting

### Port Already in Use

```bash
# Kill process on port 3000
npx kill-port 3000

# Or use different port
PORT=3001 npm run dev
```

### Module Not Found Errors

```bash
# Clear cache and reinstall
rm -rf node_modules .next
npm install
```

### TypeScript Errors

```bash
# Run type check
npm run type-check

# Check specific file
npx tsc --noEmit src/path/to/file.tsx
```

### API Connection Issues

1. Verify backend is running: `curl http://localhost:8000/api/v1/health`
2. Check CORS settings in backend
3. Verify `.env.local` has correct API URL
4. Check browser console for errors

### WebSocket Connection Issues

1. Ensure WebSocket endpoint is correct
2. Check authentication token is valid
3. Verify backend WebSocket server is running
4. Check browser console for connection errors

### Build Errors

```bash
# Clear Next.js cache
rm -rf .next

# Rebuild
npm run build
```

## Production Deployment

### Build for Production

```bash
npm run build
npm run start
```

### Docker Deployment

Build image:
```bash
docker build -t video-clipper-frontend .
```

Run container:
```bash
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=https://api.example.com \
  -e NEXT_PUBLIC_WS_URL=wss://api.example.com \
  video-clipper-frontend
```

### Environment Variables for Production

```env
NEXT_PUBLIC_API_URL=https://api.example.com
NEXT_PUBLIC_WS_URL=wss://api.example.com
NEXT_PUBLIC_APP_URL=https://app.example.com
NEXT_PUBLIC_ENABLE_ANALYTICS=true
```

## Performance Tips

1. **Use Server Components**: Default in Next.js 14
2. **Lazy Load Heavy Components**: Use `dynamic()` from `next/dynamic`
3. **Optimize Images**: Use `next/image` component
4. **Implement Code Splitting**: Automatic with Next.js
5. **Enable Caching**: TanStack Query handles this
6. **Monitor Bundle Size**: Run `npm run build` and check output

## Best Practices

### Component Structure
```typescript
'use client'; // Only if using client features

import { useState } from 'react';
import { ComponentProps } from '@/types';

export function Component({ prop1, prop2 }: ComponentProps) {
  const [state, setState] = useState(initial);

  // Handlers
  const handleClick = () => { };

  // Render
  return <div>Content</div>;
}
```

### Error Handling
```typescript
try {
  await api.someOperation();
} catch (error: any) {
  const message = error.response?.data?.message || 'Operation failed';
  console.error(message);
  // Show toast notification
}
```

### Loading States
```typescript
if (isLoading) return <Skeleton />;
if (error) return <ErrorMessage />;
if (!data) return <EmptyState />;

return <Content data={data} />;
```

## Additional Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [TanStack Query Docs](https://tanstack.com/query/latest)
- [Tailwind CSS Docs](https://tailwindcss.com/docs)
- [Radix UI Docs](https://www.radix-ui.com/docs)
- [TypeScript Handbook](https://www.typescriptlang.org/docs)

## Getting Help

1. Check this guide and README.md
2. Review Next.js documentation
3. Check browser console for errors
4. Review API response in Network tab
5. Contact the development team

## Next Steps

After setup:
1. Review the codebase structure
2. Run the development server
3. Test authentication flow
4. Create a test project
5. Upload a test video
6. Explore all features

Happy coding!
