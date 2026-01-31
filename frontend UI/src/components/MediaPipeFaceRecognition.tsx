import React, { useState, useRef, useEffect } from 'react'
import { motion } from 'framer-motion'

interface UserProfile {
  id: string
  name: string
  features: number[]
  created_at: string
  last_seen?: string
}

interface FaceDetectionResult {
  success: boolean
  faces_detected: number
  landmarks: number[][]
  features: number[]
  user_identified?: UserProfile
  confidence?: number
}

export function MediaPipeFaceRecognition() {
  const [isDetecting, setIsDetecting] = useState(false)
  const [isStreaming, setIsStreaming] = useState(false)
  const [result, setResult] = useState<FaceDetectionResult | null>(null)
  const [users, setUsers] = useState<UserProfile[]>([])
  const [newUserName, setNewUserName] = useState('')
  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const streamRef = useRef<MediaStream | null>(null)

  // Load users on component mount
  useEffect(() => {
    loadUsers()
  }, [])

  const loadUsers = async () => {
    try {
      const response = await fetch('/api/mediapipe/users')
      const data = await response.json()
      setUsers(data.users || [])
    } catch (error) {
      console.error('Failed to load users:', error)
    }
  }

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { width: 640, height: 480 } 
      })
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        streamRef.current = stream
        setIsStreaming(true)
      }
    } catch (error) {
      console.error('Camera access failed:', error)
    }
  }

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop())
      streamRef.current = null
    }
    setIsStreaming(false)
  }

  const captureFrame = async (action: 'detect' | 'register' | 'recognize') => {
    if (!videoRef.current || !canvasRef.current) return

    const canvas = canvasRef.current
    const video = videoRef.current
    const ctx = canvas.getContext('2d')
    
    if (!ctx) return

    // Draw current video frame to canvas
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    ctx.drawImage(video, 0, 0)

    // Convert to blob and send to backend
    canvas.toBlob(async (blob) => {
      if (!blob) return

      setIsDetecting(true)
      
      try {
        const formData = new FormData()
        formData.append('image', blob, 'frame.jpg')
        
        if (action === 'register' && newUserName) {
          formData.append('user_name', newUserName)
        }

        const endpoint = `/api/mediapipe/${action}`
        const response = await fetch(endpoint, {
          method: 'POST',
          body: formData
        })
        
        const data = await response.json()
        setResult(data)
        
        if (data.success && action === 'register') {
          setNewUserName('')
          loadUsers()
        }
        
      } catch (error) {
        console.error('MediaPipe operation failed:', error)
        setResult({ 
          success: false, 
          faces_detected: 0, 
          landmarks: [], 
          features: [] 
        })
      } finally {
        setIsDetecting(false)
      }
    }, 'image/jpeg', 0.8)
  }

  const deleteUser = async (userId: string) => {
    try {
      const response = await fetch(`/api/mediapipe/users/${userId}`, {
        method: 'DELETE'
      })
      
      if (response.ok) {
        loadUsers()
        setResult(null)
      }
    } catch (error) {
      console.error('Failed to delete user:', error)
    }
  }

  return (
    <div className="mediapipe-face-recognition">
      <div className="mediapipe-header">
        <h3>🎯 MediaPipe Face Recognition</h3>
        <p>468 Landmarks + ML Classifier</p>
      </div>

      <div className="camera-section">
        <div className="video-container">
          <video 
            ref={videoRef} 
            autoPlay 
            playsInline 
            muted
            className="camera-feed"
          />
          <canvas 
            ref={canvasRef} 
            style={{ display: 'none' }}
          />
        </div>

        <div className="camera-controls">
          {!isStreaming ? (
            <button 
              className="mediapipe-btn start-camera"
              onClick={startCamera}
            >
              📹 Start Camera
            </button>
          ) : (
            <button 
              className="mediapipe-btn stop-camera"
              onClick={stopCamera}
            >
              ⏹️ Stop Camera
            </button>
          )}
        </div>
      </div>

      {isStreaming && (
        <div className="detection-controls">
          <button 
            className="mediapipe-btn detect"
            onClick={() => captureFrame('detect')}
            disabled={isDetecting}
          >
            🔍 Detect Landmarks
          </button>
          
          <button 
            className="mediapipe-btn recognize"
            onClick={() => captureFrame('recognize')}
            disabled={isDetecting}
          >
            👤 Recognize Face
          </button>

          <div className="register-section">
            <input
              type="text"
              placeholder="Enter name to register"
              value={newUserName}
              onChange={(e) => setNewUserName(e.target.value)}
              className="user-name-input"
            />
            <button 
              className="mediapipe-btn register"
              onClick={() => captureFrame('register')}
              disabled={isDetecting || !newUserName.trim()}
            >
              ➕ Register User
            </button>
          </div>
        </div>
      )}

      {isDetecting && (
        <motion.div 
          className="mediapipe-loading"
          animate={{ scale: [1, 1.1, 1] }}
          transition={{ duration: 1, repeat: Infinity }}
        >
          🧠 Processing with MediaPipe...
        </motion.div>
      )}

      {result && (
        <div className={`mediapipe-result ${result.success ? 'success' : 'error'}`}>
          <h4>Detection Result:</h4>
          <div className="result-stats">
            <span>Faces: {result.faces_detected}</span>
            <span>Landmarks: {result.landmarks.length > 0 ? '468 points' : 'None'}</span>
            {result.user_identified && (
              <span className="identified-user">
                👤 {result.user_identified.name} 
                ({(result.confidence || 0).toFixed(2)}% confidence)
              </span>
            )}
          </div>
          
          {result.features.length > 0 && (
            <div className="feature-vector">
              <small>Feature Vector: [{result.features.slice(0, 5).map(f => f.toFixed(3)).join(', ')}...]</small>
            </div>
          )}
        </div>
      )}

      <div className="users-section">
        <div className="users-header">
          <h4>Registered Users ({users.length})</h4>
          <button className="mediapipe-btn refresh" onClick={loadUsers}>
            🔄 Refresh
          </button>
        </div>
        
        {users.length > 0 ? (
          <div className="users-list">
            {users.map(user => (
              <motion.div 
                key={user.id} 
                className="user-card"
                whileHover={{ scale: 1.02 }}
              >
                <div className="user-info">
                  <span className="user-name">{user.name}</span>
                  <span className="user-id">ID: {user.id}</span>
                  <span className="user-date">
                    Registered: {new Date(user.created_at).toLocaleDateString()}
                  </span>
                  {user.last_seen && (
                    <span className="user-last-seen">
                      Last seen: {new Date(user.last_seen).toLocaleString()}
                    </span>
                  )}
                </div>
                <button 
                  className="delete-user-btn"
                  onClick={() => deleteUser(user.id)}
                >
                  🗑️
                </button>
              </motion.div>
            ))}
          </div>
        ) : (
          <div className="no-users">
            <p>No users registered yet</p>
            <small>Use the camera to register your first user</small>
          </div>
        )}
      </div>

      <div className="mediapipe-info">
        <h4>MediaPipe Pipeline:</h4>
        <div className="pipeline-steps">
          <div className="step">📷 Camera Frame</div>
          <div className="arrow">→</div>
          <div className="step">🎯 MediaPipe Detection</div>
          <div className="arrow">→</div>
          <div className="step">📍 468 Landmarks</div>
          <div className="arrow">→</div>
          <div className="step">🧮 Feature Vector</div>
          <div className="arrow">→</div>
          <div className="step">🤖 ML Classifier</div>
          <div className="arrow">→</div>
          <div className="step">👤 User Profile</div>
        </div>
      </div>
    </div>
  )
}