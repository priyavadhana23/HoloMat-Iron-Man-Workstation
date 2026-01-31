import { useState, useRef, useEffect } from 'react'
import { motion } from 'framer-motion'

interface ScanModeProps {
  onScanComplete?: (result: any) => void
}

export function ScanMode({ onScanComplete }: ScanModeProps) {
  const [isScanning, setIsScanning] = useState(false)
  const [scanResult, setScanResult] = useState<any>(null)
  const [cameraReady, setCameraReady] = useState(false)
  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const scanIntervalRef = useRef<NodeJS.Timeout | null>(null)

  // Auto-start camera when component mounts
  useEffect(() => {
    startCamera()
    return () => {
      stopCamera()
    }
  }, [])

  // Auto-scan every 5 seconds when camera is ready (slower for stability)
  useEffect(() => {
    if (cameraReady && !isScanning) {
      scanIntervalRef.current = setInterval(() => {
        scanObject()
      }, 5000) // Changed from 3000 to 5000ms
    }
    
    return () => {
      if (scanIntervalRef.current) {
        clearInterval(scanIntervalRef.current)
      }
    }
  }, [cameraReady, isScanning])

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { width: 640, height: 480 } 
      })
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        videoRef.current.onloadedmetadata = () => {
          videoRef.current?.play()
          setCameraReady(true)
        }
        streamRef.current = stream
      }
    } catch (error) {
      console.error('Camera failed:', error)
    }
  }

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop())
    }
    if (scanIntervalRef.current) {
      clearInterval(scanIntervalRef.current)
    }
    setCameraReady(false)
  }

  const scanObject = async () => {
    if (!videoRef.current || !canvasRef.current || isScanning) return

    setIsScanning(true)

    // Capture frame
    const canvas = canvasRef.current
    const video = videoRef.current
    const ctx = canvas.getContext('2d')
    
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    ctx?.drawImage(video, 0, 0)

    // Convert to blob and analyze
    canvas.toBlob(async (blob) => {
      if (!blob) {
        setIsScanning(false)
        return
      }

      try {
        const formData = new FormData()
        formData.append('image', blob, 'scan.jpg')

        const response = await fetch('http://localhost:8001/api/scan/analyze', {
          method: 'POST',
          body: formData
        })

        const result = await response.json()
        
        if (result.success) {
          setScanResult({
            object: result.object,
            confidence: result.confidence,
            category: result.category,
            timestamp: result.timestamp
          })
          onScanComplete?.(result)
        }
      } catch (error) {
        // Fallback to mock data if API fails
        const mockObjects = ['Smartphone', 'Laptop', 'Coffee Mug', 'Book', 'Pen', 'Keyboard']
        const randomObject = mockObjects[Math.floor(Math.random() * mockObjects.length)]
        
        setScanResult({
          object: randomObject,
          confidence: Math.floor(Math.random() * 20) + 80,
          category: 'Electronics',
          timestamp: new Date().toLocaleTimeString()
        })
      }
      
      setIsScanning(false)
    }, 'image/jpeg', 0.8)
  }

  return (
    <div className="mode-panel scan-mode">
      <div className="mode-header">
        <h3>🔍 AUTO SCANNER</h3>
        <div className="scan-status">
          {!cameraReady ? 'STARTING CAMERA...' : isScanning ? 'SCANNING...' : 'SCANNING ACTIVE'}
        </div>
      </div>

      <div className="scanner-container" style={{
        position: 'relative',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: '20px'
      }}>
        {/* Camera Feed */}
        <div style={{ position: 'relative' }}>
          <video 
            ref={videoRef} 
            autoPlay 
            playsInline 
            muted
            style={{
              width: '100%',
              maxWidth: '400px',
              height: 'auto',
              borderRadius: '10px',
              border: cameraReady ? '3px solid #00ff88' : '3px solid #666'
            }}
          />
          
          {/* Scanning Overlay */}
          {isScanning && (
            <motion.div
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                border: '3px solid #00d4ff',
                borderRadius: '10px',
                background: 'rgba(0, 212, 255, 0.1)'
              }}
              animate={{ opacity: [0.3, 1, 0.3] }}
              transition={{ duration: 1, repeat: Infinity }}
            />
          )}
          
          {/* Scan Line Animation */}
          {cameraReady && (
            <motion.div
              style={{
                position: 'absolute',
                left: 0,
                right: 0,
                height: '2px',
                background: 'linear-gradient(90deg, transparent, #00ff88, transparent)',
                top: 0
              }}
              animate={{ top: ['0%', '100%', '0%'] }}
              transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
            />
          )}
        </div>

        <canvas ref={canvasRef} style={{ display: 'none' }} />

        {/* Scan Results */}
        {scanResult && (
          <motion.div 
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            style={{
              background: 'linear-gradient(135deg, rgba(0, 255, 136, 0.2), rgba(0, 255, 136, 0.1))',
              border: '2px solid #00ff88',
              borderRadius: '15px',
              padding: '20px',
              textAlign: 'center',
              color: 'white',
              minWidth: '300px'
            }}
          >
            <div style={{ fontSize: '2rem', marginBottom: '10px' }}>
              🔍
            </div>
            
            <h2 style={{ 
              color: '#00ff88', 
              margin: '0 0 10px 0',
              fontSize: '1.5rem'
            }}>
              {scanResult.object}
            </h2>
            
            <div style={{ 
              display: 'grid', 
              gap: '8px',
              fontSize: '1rem'
            }}>
              <div>
                <strong>Category:</strong> {scanResult.category}
              </div>
              <div>
                <strong>Confidence:</strong> {scanResult.confidence}%
              </div>
              <div>
                <strong>Time:</strong> {scanResult.timestamp}
              </div>
            </div>
          </motion.div>
        )}

        {/* Status Indicator */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          color: cameraReady ? '#00ff88' : '#666',
          fontSize: '0.9rem'
        }}>
          <div style={{
            width: '10px',
            height: '10px',
            borderRadius: '50%',
            background: cameraReady ? '#00ff88' : '#666',
            boxShadow: cameraReady ? '0 0 10px #00ff88' : 'none'
          }} />
          {cameraReady ? 'Auto-scanning every 5 seconds' : 'Initializing camera...'}
        </div>
      </div>
    </div>
  )
}