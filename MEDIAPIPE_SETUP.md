# 🎯 MediaPipe Face Recognition Setup

## 🚀 New Feature Added!

Your HoloMat project now includes **MediaPipe Face Recognition** with 468 facial landmarks and ML-based user identification.

## 📋 Installation Steps

### 1. Install MediaPipe Dependencies
```bash
cd holomat-backend
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements_mediapipe.txt
```

### 2. Restart Backend Server
```bash
uvicorn main:app --reload --port 8001
```

### 3. Access New Feature
- Go to **Scan Mode** in your HoloMat interface
- Toggle to **🎯 MediaPipe** method
- Allow camera permissions when prompted

## 🎯 Features

### Real-time Face Detection
- **468 facial landmarks** per face
- **Live camera feed** processing
- **Feature vector extraction** for ML classification

### User Management
- **Register users** with face capture
- **Recognize users** with confidence scoring
- **Delete users** and their data
- **View all registered users**

### Pipeline Flow
```
📷 Camera Frame → 🎯 MediaPipe → 📍 468 Landmarks → 🧮 Features → 🤖 ML → 👤 User Profile
```

## 🔧 API Endpoints

### Detection
- `POST /api/mediapipe/detect` - Extract face landmarks
- `POST /api/mediapipe/recognize` - Identify user from face
- `POST /api/mediapipe/register` - Register new user

### Management  
- `GET /api/mediapipe/users` - List all users
- `DELETE /api/mediapipe/users/{id}` - Delete user
- `GET /api/mediapipe/stats` - System statistics

## 🎮 Usage

### Register New User
1. Click **📹 Start Camera**
2. Enter name in input field
3. Click **➕ Register User**
4. Face will be captured and processed

### Recognize User
1. Start camera feed
2. Click **👤 Recognize Face**
3. System identifies user with confidence score

### Detect Landmarks
1. Start camera feed  
2. Click **🔍 Detect Landmarks**
3. View 468 facial landmark points

## 🔒 Data Storage

- **Users**: `face_data/mediapipe_users.json`
- **Features**: `face_data/mediapipe_features.pkl`
- **Automatic cleanup** when users are deleted

## 🚨 Troubleshooting

### Camera Not Working
- Enable camera permissions in browser
- Use HTTPS for production (required for camera access)
- Check if camera is being used by other applications

### MediaPipe Import Error
```bash
pip install mediapipe==0.10.9 opencv-python==4.8.1.78
```

### Performance Issues
- Ensure good lighting for face detection
- Keep face centered in camera frame
- Close other camera applications

## 🎨 Integration

The MediaPipe feature is seamlessly integrated into your existing HoloMat system:

- **Non-intrusive**: Doesn't affect existing OpenCV face recognition
- **Toggle-able**: Switch between legacy and MediaPipe methods
- **Styled**: Matches Iron Man theme with glowing effects
- **Responsive**: Works on desktop and mobile devices

## 🔮 Advanced Features

### Confidence Thresholding
- Adjustable similarity threshold (default: 85%)
- Cosine similarity for feature matching
- False positive reduction

### Feature Engineering
- Geometric distance calculations
- Normalized facial coordinates  
- Robust feature vectors for ML classification

---

**Your HoloMat system now has state-of-the-art face recognition! 🤖✨**