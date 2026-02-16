import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Play, Zap, Video, Sparkles } from 'lucide-react';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-900 via-slate-900 to-indigo-950">
      {/* Header */}
      <header className="border-b border-slate-800">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Video className="h-8 w-8 text-indigo-500" />
            <span className="text-xl font-bold">Video Clipper</span>
          </div>
          <nav className="flex items-center gap-4">
            <Link href="/login">
              <Button variant="ghost">Login</Button>
            </Link>
            <Link href="/register">
              <Button>Get Started</Button>
            </Link>
          </nav>
        </div>
      </header>

      {/* Hero Section */}
      <section className="container mx-auto px-4 py-24 text-center">
        <div className="max-w-4xl mx-auto space-y-8">
          <div className="inline-block px-4 py-2 bg-indigo-500/10 border border-indigo-500/20 rounded-full text-indigo-400 text-sm font-medium mb-4">
            AI-Powered Video Transformation
          </div>
          <h1 className="text-5xl md:text-7xl font-bold bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
            Transform Long Videos Into Viral Short Clips
          </h1>
          <p className="text-xl text-slate-400 max-w-2xl mx-auto">
            Upload your long-form content and let AI analyze, script, and create engaging short
            videos optimized for TikTok, Instagram Reels, and YouTube Shorts.
          </p>
          <div className="flex gap-4 justify-center">
            <Link href="/register">
              <Button size="lg" className="gap-2">
                <Play className="h-5 w-5" />
                Start Creating
              </Button>
            </Link>
            <Link href="/login">
              <Button size="lg" variant="outline">
                Watch Demo
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="container mx-auto px-4 py-24">
        <h2 className="text-3xl font-bold text-center mb-16">Powerful Features</h2>
        <div className="grid md:grid-cols-3 gap-8">
          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-8 space-y-4">
            <div className="h-12 w-12 bg-indigo-500/10 rounded-lg flex items-center justify-center">
              <Zap className="h-6 w-6 text-indigo-400" />
            </div>
            <h3 className="text-xl font-semibold">AI-Powered Analysis</h3>
            <p className="text-slate-400">
              Advanced AI analyzes your video to identify key moments, highlights, and engaging
              scenes automatically.
            </p>
          </div>

          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-8 space-y-4">
            <div className="h-12 w-12 bg-purple-500/10 rounded-lg flex items-center justify-center">
              <Sparkles className="h-6 w-6 text-purple-400" />
            </div>
            <h3 className="text-xl font-semibold">Smart Script Generation</h3>
            <p className="text-slate-400">
              Generate engaging scripts with attention-grabbing hooks tailored for each social
              media platform.
            </p>
          </div>

          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-8 space-y-4">
            <div className="h-12 w-12 bg-pink-500/10 rounded-lg flex items-center justify-center">
              <Video className="h-6 w-6 text-pink-400" />
            </div>
            <h3 className="text-xl font-semibold">Professional Timeline Editor</h3>
            <p className="text-slate-400">
              Fine-tune your clips with a powerful timeline editor. Add effects, transitions, and
              export in multiple formats.
            </p>
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="container mx-auto px-4 py-24">
        <h2 className="text-3xl font-bold text-center mb-16">How It Works</h2>
        <div className="max-w-4xl mx-auto space-y-8">
          <div className="flex gap-6 items-start">
            <div className="flex-shrink-0 h-12 w-12 bg-indigo-500 rounded-full flex items-center justify-center text-xl font-bold">
              1
            </div>
            <div>
              <h3 className="text-xl font-semibold mb-2">Upload Your Video</h3>
              <p className="text-slate-400">
                Upload your long-form video content. We support all major video formats.
              </p>
            </div>
          </div>

          <div className="flex gap-6 items-start">
            <div className="flex-shrink-0 h-12 w-12 bg-purple-500 rounded-full flex items-center justify-center text-xl font-bold">
              2
            </div>
            <div>
              <h3 className="text-xl font-semibold mb-2">AI Analysis</h3>
              <p className="text-slate-400">
                Our AI analyzes your video, identifying scenes, key moments, and transcribing audio
                automatically.
              </p>
            </div>
          </div>

          <div className="flex gap-6 items-start">
            <div className="flex-shrink-0 h-12 w-12 bg-pink-500 rounded-full flex items-center justify-center text-xl font-bold">
              3
            </div>
            <div>
              <h3 className="text-xl font-semibold mb-2">Generate Scripts</h3>
              <p className="text-slate-400">
                Choose your platform and tone. We generate optimized scripts with engaging hooks.
              </p>
            </div>
          </div>

          <div className="flex gap-6 items-start">
            <div className="flex-shrink-0 h-12 w-12 bg-indigo-400 rounded-full flex items-center justify-center text-xl font-bold">
              4
            </div>
            <div>
              <h3 className="text-xl font-semibold mb-2">Edit & Export</h3>
              <p className="text-slate-400">
                Fine-tune your clips in our timeline editor and export ready-to-share videos.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="container mx-auto px-4 py-24">
        <div className="max-w-4xl mx-auto bg-gradient-to-r from-indigo-600 to-purple-600 rounded-2xl p-12 text-center">
          <h2 className="text-4xl font-bold mb-4">Ready to Create Viral Content?</h2>
          <p className="text-xl text-indigo-100 mb-8">
            Join thousands of creators transforming their videos into engaging short clips.
          </p>
          <Link href="/register">
            <Button size="lg" variant="secondary" className="gap-2">
              <Play className="h-5 w-5" />
              Get Started Free
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-800 py-8">
        <div className="container mx-auto px-4 text-center text-slate-500">
          <p>2024 Video Clipper. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}
