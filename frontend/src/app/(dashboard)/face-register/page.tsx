'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import WebcamCapture from '@/components/webcam/WebcamCapture';
import { faceAPI } from '@/lib/api';
import { FaceStatus } from '@/types';

export default function FaceRegisterPage() {
  const router = useRouter();
  const [faceStatus, setFaceStatus] = useState<FaceStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    checkFaceStatus();
  }, []);

  const checkFaceStatus = async () => {
    try {
      const response = await faceAPI.getStatus();
      setFaceStatus(response.data);
    } catch (err) {
      console.error('Failed to check face status:', err);
    }
  };

  const handleCapture = async (imageSrc: string) => {
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      const response = await faceAPI.register(imageSrc);

      if (response.data.success) {
        setSuccess(response.data.message);
        checkFaceStatus();
      } else {
        setError(response.data.message);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to register face');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <Link href="/lectures" className="text-xl font-bold text-gray-900">
                Face Verification MVP
              </Link>
            </div>
            <div className="flex items-center space-x-4">
              <Link href="/lectures" className="text-gray-600 hover:text-gray-900">
                Lectures
              </Link>
              <button
                onClick={() => {
                  localStorage.removeItem('token');
                  router.push('/login');
                }}
                className="text-gray-600 hover:text-gray-900"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-2xl mx-auto py-8 px-4">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">
            Face Registration
          </h1>

          {faceStatus?.has_face_registered && (
            <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
              <p className="text-green-800">
                <strong>Face already registered</strong>
              </p>
              <p className="text-sm text-green-600 mt-1">
                Registered on: {new Date(faceStatus.registration_date!).toLocaleDateString()}
              </p>
              <p className="text-sm text-green-600">
                You can re-register to update your face data.
              </p>
            </div>
          )}

          <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <h3 className="font-medium text-blue-900">Instructions:</h3>
            <ul className="mt-2 text-sm text-blue-800 list-disc list-inside">
              <li>Ensure your face is well-lit and clearly visible</li>
              <li>Look directly at the camera</li>
              <li>Remove sunglasses or hats if possible</li>
              <li>Keep a neutral or slight smile expression</li>
            </ul>
          </div>

          {error && (
            <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-red-800">{error}</p>
            </div>
          )}

          {success && (
            <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
              <p className="text-green-800">{success}</p>
            </div>
          )}

          <WebcamCapture onCapture={handleCapture} disabled={loading} />

          {loading && (
            <div className="mt-4 text-center">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
              <p className="mt-2 text-gray-600">Processing your face...</p>
            </div>
          )}

          <div className="mt-6 text-center">
            <Link
              href="/lectures"
              className="text-blue-600 hover:text-blue-800 font-medium"
            >
              Skip for now →
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}
