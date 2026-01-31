from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
import cv2
import numpy as np
import mediapipe as mp
import json
import os
from datetime import datetime
from typing import List, Optional
import uuid
from sklearn.metrics.pairwise import cosine_similarity
import pickle

router = APIRouter()

# MediaPipe setup
mp_face_detection = mp.solutions.face_detection
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils

# Initialize MediaPipe models
face_detection = mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.5)
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=True,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5
)

# Data storage paths
USERS_DB_PATH = "face_data/mediapipe_users.json"
FEATURES_DB_PATH = "face_data/mediapipe_features.pkl"

# Ensure directories exist
os.makedirs("face_data", exist_ok=True)

def load_users_db():
    """Load users database"""
    if os.path.exists(USERS_DB_PATH):
        with open(USERS_DB_PATH, 'r') as f:
            return json.load(f)
    return {}

def save_users_db(users_db):
    """Save users database"""
    with open(USERS_DB_PATH, 'w') as f:
        json.dump(users_db, f, indent=2)

def load_features_db():
    """Load features database"""
    if os.path.exists(FEATURES_DB_PATH):
        with open(FEATURES_DB_PATH, 'rb') as f:
            return pickle.load(f)
    return {}

def save_features_db(features_db):
    """Save features database"""
    with open(FEATURES_DB_PATH, 'wb') as f:
        pickle.dump(features_db, f)

def extract_face_landmarks(image):
    """Extract 468 face landmarks using MediaPipe"""
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_image)
    
    if results.multi_face_landmarks:
        landmarks = []
        for face_landmarks in results.multi_face_landmarks:
            face_points = []
            for landmark in face_landmarks.landmark:
                face_points.extend([landmark.x, landmark.y, landmark.z])
            landmarks.append(face_points)
        return landmarks
    return []

def create_feature_vector(landmarks):
    """Create feature vector from landmarks"""
    if not landmarks or len(landmarks) == 0:
        return []
    
    # Use first face landmarks
    face_landmarks = landmarks[0]
    
    # Convert to numpy array and reshape
    points = np.array(face_landmarks).reshape(-1, 3)
    
    # Calculate geometric features
    features = []
    
    # Distance-based features (key facial distances)
    key_points = {
        'left_eye': points[33],      # Left eye corner
        'right_eye': points[263],    # Right eye corner
        'nose_tip': points[1],       # Nose tip
        'mouth_left': points[61],    # Mouth left corner
        'mouth_right': points[291],  # Mouth right corner
        'chin': points[18]           # Chin point
    }
    
    # Calculate distances between key points
    point_names = list(key_points.keys())
    for i in range(len(point_names)):
        for j in range(i + 1, len(point_names)):
            p1 = key_points[point_names[i]]
            p2 = key_points[point_names[j]]
            distance = np.linalg.norm(p1 - p2)
            features.append(distance)
    
    # Add normalized coordinates of key points
    for point in key_points.values():
        features.extend(point[:2])  # Only x, y coordinates
    
    return features

def find_best_match(feature_vector, threshold=0.85):
    """Find best matching user based on feature similarity"""
    features_db = load_features_db()
    
    if not features_db or not feature_vector:
        return None, 0.0
    
    best_match = None
    best_similarity = 0.0
    
    query_vector = np.array(feature_vector).reshape(1, -1)
    
    for user_id, stored_features in features_db.items():
        stored_vector = np.array(stored_features).reshape(1, -1)
        
        # Calculate cosine similarity
        similarity = cosine_similarity(query_vector, stored_vector)[0][0]
        
        if similarity > best_similarity and similarity >= threshold:
            best_similarity = similarity
            best_match = user_id
    
    return best_match, best_similarity

@router.post("/mediapipe/detect")
async def detect_faces(image: UploadFile = File(...)):
    """Detect faces and extract landmarks"""
    try:
        # Read image
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image format")
        
        # Extract landmarks
        landmarks = extract_face_landmarks(img)
        
        # Create feature vector
        features = []
        if landmarks:
            features = create_feature_vector(landmarks)
        
        return JSONResponse({
            "success": True,
            "faces_detected": len(landmarks),
            "landmarks": landmarks,
            "features": features,
            "message": f"Detected {len(landmarks)} face(s) with 468 landmarks each"
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "faces_detected": 0,
            "landmarks": [],
            "features": [],
            "error": str(e)
        })

@router.post("/mediapipe/register")
async def register_user(image: UploadFile = File(...), user_name: str = Form(...)):
    """Register a new user with face features"""
    try:
        # Read image
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image format")
        
        # Extract landmarks and features
        landmarks = extract_face_landmarks(img)
        
        if not landmarks:
            return JSONResponse({
                "success": False,
                "message": "No face detected in the image"
            })
        
        features = create_feature_vector(landmarks)
        
        if not features:
            return JSONResponse({
                "success": False,
                "message": "Failed to extract face features"
            })
        
        # Generate user ID
        user_id = str(uuid.uuid4())
        
        # Load databases
        users_db = load_users_db()
        features_db = load_features_db()
        
        # Store user info
        users_db[user_id] = {
            "id": user_id,
            "name": user_name,
            "created_at": datetime.now().isoformat(),
            "features_length": len(features)
        }
        
        # Store features
        features_db[user_id] = features
        
        # Save databases
        save_users_db(users_db)
        save_features_db(features_db)
        
        return JSONResponse({
            "success": True,
            "user_id": user_id,
            "faces_detected": len(landmarks),
            "landmarks": landmarks,
            "features": features,
            "message": f"User '{user_name}' registered successfully"
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        })

@router.post("/mediapipe/recognize")
async def recognize_user(image: UploadFile = File(...)):
    """Recognize a user from face features"""
    try:
        # Read image
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image format")
        
        # Extract landmarks and features
        landmarks = extract_face_landmarks(img)
        
        if not landmarks:
            return JSONResponse({
                "success": False,
                "faces_detected": 0,
                "landmarks": [],
                "features": [],
                "message": "No face detected in the image"
            })
        
        features = create_feature_vector(landmarks)
        
        if not features:
            return JSONResponse({
                "success": False,
                "faces_detected": len(landmarks),
                "landmarks": landmarks,
                "features": [],
                "message": "Failed to extract face features"
            })
        
        # Find best match
        user_id, confidence = find_best_match(features)
        
        response_data = {
            "success": True,
            "faces_detected": len(landmarks),
            "landmarks": landmarks,
            "features": features
        }
        
        if user_id:
            users_db = load_users_db()
            user_info = users_db.get(user_id)
            
            if user_info:
                # Update last seen
                user_info["last_seen"] = datetime.now().isoformat()
                users_db[user_id] = user_info
                save_users_db(users_db)
                
                response_data.update({
                    "user_identified": user_info,
                    "confidence": confidence * 100,
                    "message": f"User '{user_info['name']}' recognized with {confidence*100:.1f}% confidence"
                })
            else:
                response_data["message"] = "User ID found but user data missing"
        else:
            response_data["message"] = "No matching user found"
        
        return JSONResponse(response_data)
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "faces_detected": 0,
            "landmarks": [],
            "features": [],
            "error": str(e)
        })

@router.get("/mediapipe/users")
async def get_users():
    """Get all registered users"""
    try:
        users_db = load_users_db()
        users_list = list(users_db.values())
        
        return JSONResponse({
            "success": True,
            "users": users_list,
            "count": len(users_list)
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "users": [],
            "error": str(e)
        })

@router.delete("/mediapipe/users/{user_id}")
async def delete_user(user_id: str):
    """Delete a user and their features"""
    try:
        users_db = load_users_db()
        features_db = load_features_db()
        
        if user_id not in users_db:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_name = users_db[user_id]["name"]
        
        # Remove from both databases
        del users_db[user_id]
        if user_id in features_db:
            del features_db[user_id]
        
        # Save databases
        save_users_db(users_db)
        save_features_db(features_db)
        
        return JSONResponse({
            "success": True,
            "message": f"User '{user_name}' deleted successfully"
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        })

@router.get("/mediapipe/stats")
async def get_stats():
    """Get MediaPipe system statistics"""
    try:
        users_db = load_users_db()
        features_db = load_features_db()
        
        return JSONResponse({
            "success": True,
            "total_users": len(users_db),
            "total_features": len(features_db),
            "landmark_points": 468,
            "feature_vector_size": len(list(features_db.values())[0]) if features_db else 0
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        })