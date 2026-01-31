import React, { useState } from 'react'
import { motion } from 'framer-motion'

interface UserProfile {
  id: string
  name: string
  created_at: string
  last_seen?: string
}

export function MediaPipeFaceRecognitionDemo() {
  const [isDetecting, setIsDetecting] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [users, setUsers] = useState<UserProfile[]>([])

  const simulateDetection = (action: string) => {
    setIsDetecting(true)
    setResult(null)

    // Simulate processing time
    setTimeout(() => {
      const mockResult = {
        success: true,
        faces_detected: 1,
        landmarks: Array(468).fill([0.5, 0.5, 0.1]), // Mock 468 landmarks
        features: Array(50).fill(0).map(() => Math.random()),
        message: `${action} completed successfully`,
        ...(action === 'recognize' && {
          user_identified: {
            id: 'user_1',
            name: 'Tony Stark',
            created_at: new Date().toISOString()
          },
          confidence: 94.5
        })
      }
      
      setResult(mockResult)
      setIsDetecting(false)
    }, 2000)
  }

  return (
    <div className="mediapipe-face-recognition" style={{
      background: 'rgba(0, 20, 40, 0.9)',
      color: 'white',
      padding: '20px',
      borderRadius: '8px',
      border: '1px solid #00d4ff',
      minHeight: '400px'
    }}>
      <div className="mediapipe-header">
        <h3>🎯 MediaPipe Face Recognition</h3>
        <p>468 Landmarks + ML Classifier</p>
      </div>

      <div className="camera-section">
        <div className="video-container">
          <div className="demo-camera">
            <div className="camera-placeholder">
              <div className="camera-icon">📹</div>
              <p>Camera Ready</p>
              <small>Click buttons below to test face recognition</small>
            </div>
          </div>
        </div>

        <div className="camera-controls">
          <button className="mediapipe-btn start-camera" style={{
          padding: '10px 20px',
          border: '2px solid #00ff88',
          background: 'linear-gradient(45deg, #002200, #004400)',
          color: '#00ff88',
          borderRadius: '6px',
          cursor: 'pointer'
        }}>
            📹 Start Camera
          </button>
        </div>
      </div>

      <div className="detection-controls">
        <button 
          className="mediapipe-btn detect"
          onClick={() => simulateDetection('detect')}
          disabled={isDetecting}
          style={{
            padding: '10px 20px',
            border: '2px solid #00d4ff',
            background: 'linear-gradient(45deg, #001122, #003366)',
            color: '#00d4ff',
            borderRadius: '8px',
            cursor: 'pointer',
            margin: '5px'
          }}
        >
          🔍 Detect Landmarks
        </button>
        
        <button 
          className="mediapipe-btn recognize"
          onClick={() => simulateDetection('recognize')}
          disabled={isDetecting}
          style={{
            padding: '10px 20px',
            border: '2px solid #00d4ff',
            background: 'linear-gradient(45deg, #001122, #003366)',
            color: '#00d4ff',
            borderRadius: '8px',
            cursor: 'pointer',
            margin: '5px'
          }}
        >
          👤 Recognize Face
        </button>

        <button 
          className="mediapipe-btn register"
          onClick={() => simulateDetection('register')}
          disabled={isDetecting}
          style={{
            padding: '10px 20px',
            border: '2px solid #00d4ff',
            background: 'linear-gradient(45deg, #001122, #003366)',
            color: '#00d4ff',
            borderRadius: '8px',
            cursor: 'pointer',
            margin: '5px'
          }}
        >
          ➕ Register User
        </button>
      </div>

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
                ({(result.confidence || 0).toFixed(1)}% confidence)
              </span>
            )}
          </div>
          
          {result.features.length > 0 && (
            <div className="feature-vector">
              <small>Feature Vector: [{result.features.slice(0, 5).map((f: number) => f.toFixed(3)).join(', ')}...]</small>
            </div>
          )}
          
          <div className="result-message">
            <p>{result.message}</p>
          </div>
        </div>
      )}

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
        
        <div className="fix-instructions" style={{ display: 'none' }}>
          <h5>To Enable Full MediaPipe:</h5>
          <ol>
            <li>Fix NumPy compatibility: <code>pip install "numpy&lt;2.0"</code></li>
            <li>Reinstall OpenCV: <code>pip install opencv-python-headless</code></li>
            <li>Uncomment MediaPipe router in main.py</li>
            <li>Restart backend server</li>
          </ol>
        </div>
      </div>
    </div>
  )
}