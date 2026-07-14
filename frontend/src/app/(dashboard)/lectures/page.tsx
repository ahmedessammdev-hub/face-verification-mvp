'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import Webcam from 'react-webcam';
import { lectureAPI, faceAPI } from '@/lib/api';
import { Lecture, FaceStatus } from '@/types';

export default function LecturesPage() {
  const router = useRouter();
  const webcamRef = useRef<Webcam>(null);
  const [lectures, setLectures] = useState<Lecture[]>([]);
  const [faceStatus, setFaceStatus] = useState<FaceStatus | null>(null);
  const [selectedLecture, setSelectedLecture] = useState<Lecture | null>(null);
  const [verifying, setVerifying] = useState(false);
  const [verificationResult, setVerificationResult] = useState<{
    verified: boolean;
    message: string;
    similarity?: number;
  } | null>(null);
  const [showWebcam, setShowWebcam] = useState(false);
  const [autoVerifyInterval, setAutoVerifyInterval] = useState<NodeJS.Timeout | null>(null);

  useEffect(() => {
    checkAuth();
    loadLectures();
    checkFaceStatus();

    return () => {
      if (autoVerifyInterval) {
        clearInterval(autoVerifyInterval);
      }
    };
  }, []);

  const checkAuth = () => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
    }
  };

  const loadLectures = async () => {
    try {
      const response = await lectureAPI.list();
      setLectures(response.data);
    } catch (err) {
      console.error('Failed to load lectures:', err);
    }
  };

  const checkFaceStatus = async () => {
    try {
      const response = await faceAPI.getStatus();
      setFaceStatus(response.data);
    } catch (err) {
      console.error('Failed to check face status:', err);
    }
  };

  const verifyIdentity = useCallback(async () => {
    if (!webcamRef.current) return;

    const imageSrc = webcamRef.current.getScreenshot();
    if (!imageSrc) return;

    setVerifying(true);
    setVerificationResult(null);

    try {
      const response = await faceAPI.verify(imageSrc);
      setVerificationResult({
        verified: response.data.verified,
        message: response.data.message,
        similarity: response.data.similarity,
      });

      if (response.data.verified && selectedLecture) {
        setTimeout(() => {
          setShowWebcam(false);
          setVerificationResult(null);
        }, 2000);
      }
    } catch (err: any) {
      setVerificationResult({
        verified: false,
        message: err.response?.data?.detail || 'Verification failed',
      });
    } finally {
      setVerifying(false);
    }
  }, [selectedLecture]);

  const handleLectureClick = async (lecture: Lecture) => {
    setSelectedLecture(lecture);

    if (!faceStatus?.has_face_registered) {
      alert('Please register your face first before accessing lectures.');
      router.push('/face-register');
      return;
    }

    setShowWebcam(true);
    setVerificationResult(null);

    setTimeout(() => {
      verifyIdentity();
    }, 1000);
  };

  const startAutoVerify = () => {
    const interval = setInterval(() => {
      if (showWebcam && !verifying) {
        verifyIdentity();
      }
    }, 20000);
    setAutoVerifyInterval(interval);
  };

  const stopAutoVerify = () => {
    if (autoVerifyInterval) {
      clearInterval(autoVerifyInterval);
      setAutoVerifyInterval(null);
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
              <Link href="/face-register" className="text-gray-600 hover:text-gray-900">
                {faceStatus?.has_face_registered ? 'Update Face' : 'Register Face'}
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

      <main className="max-w-7xl mx-auto py-8 px-4">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Lectures</h1>
          <p className="mt-2 text-gray-600">
            Select a lecture to start learning. Face verification is required.
          </p>
        </div>

        {!faceStatus?.has_face_registered && (
          <div className="mb-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
            <p className="text-yellow-800">
              <strong>Action Required:</strong> Please{' '}
              <Link href="/face-register" className="underline font-medium">
                register your face
              </Link>{' '}
              before accessing lectures.
            </p>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {lectures.map((lecture) => (
            <div
              key={lecture.id}
              className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow"
            >
              <div className="h-40 bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                <svg
                  className="w-16 h-16 text-white"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z"
                  />
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
              </div>
              <div className="p-4">
                <h3 className="text-lg font-semibold text-gray-900">
                  {lecture.title}
                </h3>
                <button
                  onClick={() => handleLectureClick(lecture)}
                  disabled={!faceStatus?.has_face_registered}
                  className="mt-4 w-full py-2 px-4 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  Start Lecture
                </button>
              </div>
            </div>
          ))}
        </div>
      </main>

      {showWebcam && (
        <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
            <h2 className="text-xl font-bold text-gray-900 mb-4">
              Identity Verification
            </h2>

            <div className="relative w-full aspect-video bg-gray-900 rounded-lg overflow-hidden mb-4">
              <Webcam
                ref={webcamRef}
                audio={false}
                screenshotFormat="image/jpeg"
                videoConstraints={{
                  width: 640,
                  height: 480,
                  facingMode: 'user',
                }}
                className="w-full h-full object-cover"
              />

              <div className="absolute inset-0 border-4 border-dashed border-blue-500 rounded-lg pointer-events-none m-4"></div>
            </div>

            {verificationResult && (
              <div
                className={`p-4 rounded-lg mb-4 ${
                  verificationResult.verified
                    ? 'bg-green-50 border border-green-200'
                    : 'bg-red-50 border border-red-200'
                }`}
              >
                <p
                  className={`font-medium ${
                    verificationResult.verified ? 'text-green-800' : 'text-red-800'
                  }`}
                >
                  {verificationResult.verified ? '✓ Verified' : '✗ Not Verified'}
                </p>
                <p
                  className={`text-sm mt-1 ${
                    verificationResult.verified ? 'text-green-600' : 'text-red-600'
                  }`}
                >
                  {verificationResult.message}
                </p>
                {verificationResult.similarity !== undefined && (
                  <p className="text-sm text-gray-500 mt-1">
                    Similarity: {(verificationResult.similarity * 100).toFixed(1)}%
                  </p>
                )}
              </div>
            )}

            {verifying && (
              <div className="text-center mb-4">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
                <p className="mt-2 text-gray-600">Verifying your identity...</p>
              </div>
            )}

            <div className="flex space-x-4">
              <button
                onClick={() => {
                  setShowWebcam(false);
                  setVerificationResult(null);
                  setSelectedLecture(null);
                  stopAutoVerify();
                }}
                className="flex-1 py-2 px-4 border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-50 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={verifyIdentity}
                disabled={verifying}
                className="flex-1 py-2 px-4 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 transition-colors"
              >
                {verifying ? 'Verifying...' : 'Retry'}
              </button>
            </div>

            {verificationResult?.verified && selectedLecture && (
              <div className="mt-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <p className="text-blue-800 font-medium">Access Granted!</p>
                <p className="text-sm text-blue-600 mt-1">
                  Starting lecture: {selectedLecture.title}
                </p>
                <div className="mt-4 h-48 bg-gray-900 rounded-lg flex items-center justify-center">
                  <p className="text-white">Video Player Placeholder</p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
