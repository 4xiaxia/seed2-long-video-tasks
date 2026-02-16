'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { useProjects } from '@/hooks/useProjects';
import { useVideo } from '@/hooks/useVideo';
import { Upload, File, X, CheckCircle } from 'lucide-react';

export default function UploadPage() {
  const router = useRouter();
  const { createProject } = useProjects();
  const [projectName, setProjectName] = useState('');
  const [description, setDescription] = useState('');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [projectId, setProjectId] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploadComplete, setUploadComplete] = useState(false);

  const { uploadVideo, uploadProgress, isUploading } = useVideo(projectId || '');

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const files = Array.from(e.dataTransfer.files);
    const videoFile = files.find((file) => file.type.startsWith('video/'));

    if (videoFile) {
      setSelectedFile(videoFile);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleUpload = async () => {
    if (!projectName || !selectedFile) return;

    try {
      // Create project first
      const project = await createProject({ name: projectName, description });
      setProjectId(project.id);

      // Upload video
      await uploadVideo(selectedFile);
      setUploadComplete(true);

      // Redirect after a brief delay
      setTimeout(() => {
        router.push(`/dashboard/projects/${project.id}`);
      }, 1500);
    } catch (error) {
      console.error('Upload failed:', error);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Upload Video</h1>
        <p className="text-slate-400 mt-1">Create a new project and upload your video</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Project Details</CardTitle>
          <CardDescription>Give your project a name and description</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <label htmlFor="projectName" className="text-sm font-medium">
              Project Name
            </label>
            <Input
              id="projectName"
              placeholder="My Awesome Video"
              value={projectName}
              onChange={(e) => setProjectName(e.target.value)}
              disabled={isUploading || uploadComplete}
            />
          </div>

          <div className="space-y-2">
            <label htmlFor="description" className="text-sm font-medium">
              Description (Optional)
            </label>
            <Textarea
              id="description"
              placeholder="Describe your video project..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              disabled={isUploading || uploadComplete}
              rows={3}
            />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Upload Video</CardTitle>
          <CardDescription>
            Drag and drop your video file or click to browse
          </CardDescription>
        </CardHeader>
        <CardContent>
          {!selectedFile ? (
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={`upload-zone ${isDragging ? 'drag-over' : ''}`}
            >
              <input
                type="file"
                accept="video/*"
                onChange={handleFileSelect}
                className="hidden"
                id="video-upload"
                disabled={isUploading || uploadComplete}
              />
              <label
                htmlFor="video-upload"
                className="flex flex-col items-center justify-center cursor-pointer"
              >
                <Upload className="h-12 w-12 text-slate-400 mb-4" />
                <p className="text-lg font-medium mb-1">Drop your video here</p>
                <p className="text-sm text-slate-400">or click to browse</p>
                <p className="text-xs text-slate-500 mt-2">
                  Supports MP4, MOV, AVI, MKV (Max 5GB)
                </p>
              </label>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center gap-4 p-4 bg-slate-800 rounded-lg">
                <File className="h-10 w-10 text-indigo-400" />
                <div className="flex-1">
                  <p className="font-medium">{selectedFile.name}</p>
                  <p className="text-sm text-slate-400">
                    {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                  </p>
                </div>
                {!isUploading && !uploadComplete && (
                  <Button
                    variant="ghost"
                    size="icon"
                    onClick={() => setSelectedFile(null)}
                  >
                    <X className="h-5 w-5" />
                  </Button>
                )}
                {uploadComplete && <CheckCircle className="h-6 w-6 text-green-500" />}
              </div>

              {isUploading && (
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span>Uploading...</span>
                    <span>{Math.round(uploadProgress)}%</span>
                  </div>
                  <Progress value={uploadProgress} />
                </div>
              )}

              {uploadComplete && (
                <div className="bg-green-600/10 border border-green-600/20 text-green-400 px-4 py-3 rounded-lg text-sm flex items-center gap-2">
                  <CheckCircle className="h-4 w-4" />
                  Upload complete! Redirecting to project...
                </div>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      <div className="flex gap-4">
        <Button
          variant="outline"
          onClick={() => router.back()}
          disabled={isUploading || uploadComplete}
        >
          Cancel
        </Button>
        <Button
          onClick={handleUpload}
          disabled={!projectName || !selectedFile || isUploading || uploadComplete}
          className="flex-1"
        >
          {isUploading ? 'Uploading...' : uploadComplete ? 'Complete!' : 'Upload & Continue'}
        </Button>
      </div>
    </div>
  );
}
