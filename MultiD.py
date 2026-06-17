import cv2
import mediapipe as mp
import numpy as np
from PIL import Image, ImageDraw, ImageFont  # 导入PIL库
import time
import math
import sqlite3
import sys
from datetime import datetime

# 初始化MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# 核心健康维度标准范围常量
class HealthStandards:
    # 脊柱形态标准
    CERVICAL_CURVATURE_NORMAL = (20, 40)  # 颈椎曲度正常范围
    LUMBAR_CURVATURE_NORMAL = (30, 50)    # 腰椎曲度正常范围
    SCOLIOSIS_NORMAL = 10                 # 脊柱侧弯正常范围(角度)
    
    # 关节功能标准
    KNEE_STRAIGHT_NORMAL = (-10, 5)       # 膝关节站立位角度正常范围(允许过伸)
    HIP_INTURN_NORMAL = (30, 45)          # 髋关节内旋角度正常范围
    Q_ANGLE_MALE_NORMAL = (11, 13)        # 男性Q角正常范围
    Q_ANGLE_FEMALE_NORMAL = (13, 15)      # 女性Q角正常范围
    
    # 身体力线标准
    SAGITTAL_OFFSET_NORMAL = 2            # 矢状面偏移正常范围(cm)
    CORONAL_PELVIS_NORMAL = 1             # 冠状面骨盆倾斜正常范围(cm)
    
    # 平衡能力标准
    SINGLE_LEG_STAND_NORMAL = 30          # 单腿站立时间正常范围(s)
    COG_SWAY_FRONT_BACK = 3               # 重心前后晃动正常范围(cm)
    COG_SWAY_LEFT_RIGHT = 2               # 重心左右晃动正常范围(cm)


def calculate_angle(a, b):
    """计算向量ba与垂直轴（向下为正）之间的夹角"""
    ba = (a.x - b.x, a.y - b.y)
    vertical = (0, 1)  # 垂直向量的方向 (0, 1) 向下

    dot_product = ba[0] * vertical[0] + ba[1] * vertical[1]
    mod_ba = np.sqrt(ba[0] ** 2 + ba[1] ** 2)
    mod_vertical = np.sqrt(vertical[0] ** 2 + vertical[1] ** 2)

    cosine_angle = dot_product / (mod_ba * mod_vertical)
    angle = np.arccos(np.clip(cosine_angle, -1, 1))
    return np.degrees(angle)


def calculate_vector_angle(v1, v2):
    """计算两个向量之间的夹角"""
    # 将关键点转换为向量
    vec1 = np.array([v1[0].x - v1[1].x, v1[0].y - v1[1].y])
    vec2 = np.array([v2[1].x - v2[0].x, v2[1].y - v2[0].y])
    
    # 计算点积
    dot_product = np.dot(vec1, vec2)
    
    # 计算向量长度
    vec1_len = np.linalg.norm(vec1)
    vec2_len = np.linalg.norm(vec2)
    
    # 计算余弦值
    cos_theta = dot_product / (vec1_len * vec2_len)
    cos_theta = np.clip(cos_theta, -1, 1)  # 防止数值误差
    
    # 转换为角度
    theta = np.arccos(cos_theta)
    return np.degrees(theta)


def calculate_distance(p1, p2, img_width):
    """计算两个关键点之间的距离（转换为厘米，假设标准肩宽为40cm）"""
    # 假设标准肩宽为40cm，用于将像素转换为厘米
    standard_shoulder_width = 40  # cm
    
    # 计算像素距离
    pixel_dist = math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2) * img_width
    
    # 估计实际距离（简化计算，基于肩宽比例）
    # 这里使用一个简化的转换，实际应用中可能需要更精确的校准
    cm_per_pixel = standard_shoulder_width / (img_width * 0.3)  # 假设肩宽占图像宽度的30%
    
    return pixel_dist * cm_per_pixel


def get_c7_position(landmarks):
    """估算C7位置（基于肩中点向下延伸）"""
    left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
    right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
    
    # 计算肩中点
    mid_shoulder_x = (left_shoulder.x + right_shoulder.x) / 2
    mid_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
    
    # C7位置在肩中点下方约2cm（转换为图像比例）
    # 这里使用简化估计，实际可能需要根据人体比例调整
    c7_y_offset = 0.05  # 相对于图像高度的偏移
    
    # 创建虚拟C7点
    class C7Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y
    
    return C7Point(mid_shoulder_x, mid_shoulder_y + c7_y_offset)


def get_c2_position(landmarks):
    """估算C2位置（基于头部关键点）"""
    nose = landmarks[mp_pose.PoseLandmark.NOSE]
    left_eye = landmarks[mp_pose.PoseLandmark.LEFT_EYE]
    right_eye = landmarks[mp_pose.PoseLandmark.RIGHT_EYE]
    
    # 计算头部中线
    head_center_x = (left_eye.x + right_eye.x) / 2
    
    # C2位置在鼻子下方约2cm（转换为图像比例）
    c2_y_offset = 0.08  # 相对于图像高度的偏移
    
    # 创建虚拟C2点
    class C2Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y
    
    return C2Point(head_center_x, nose.y + c2_y_offset)


def calculate_cervical_curvature(landmarks):
    """计算颈椎矢状面曲度（基于文档算法）"""
    try:
        # 获取关键点
        c2 = get_c2_position(landmarks)
        left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
        c7 = get_c7_position(landmarks)
        
        # 近似C4位置（肩中点上方）
        class C4Point:
            def __init__(self, x, y):
                self.x = x
                self.y = y
        
        mid_shoulder_x = (left_shoulder.x + right_shoulder.x) / 2
        mid_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
        c4 = C4Point(mid_shoulder_x, mid_shoulder_y - 0.03)  # 肩中点上方约3%
        
        # 计算向量和角度
        vec_c2_c4 = [(c4.x - c2.x), (c4.y - c2.y)]
        vec_c4_c7 = [(c7.x - c4.x), (c7.y - c4.y)]
        
        # 计算向量夹角
        dot_product = vec_c2_c4[0] * vec_c4_c7[0] + vec_c2_c4[1] * vec_c4_c7[1]
        mod_vec1 = math.sqrt(vec_c2_c4[0]**2 + vec_c2_c4[1]**2)
        mod_vec2 = math.sqrt(vec_c4_c7[0]**2 + vec_c4_c7[1]**2)
        
        if mod_vec1 * mod_vec2 == 0:
            return None
        
        cos_theta = dot_product / (mod_vec1 * mod_vec2)
        cos_theta = np.clip(cos_theta, -1, 1)
        theta = np.arccos(cos_theta)
        
        return np.degrees(theta)
    except:
        return None


def calculate_scoliosis_cobb(landmarks):
    """计算脊柱侧弯Cobb角（简化版）"""
    try:
        # 获取肩膀和髋部中心点
        left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
        left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
        
        shoulder_center_x = (left_shoulder.x + right_shoulder.x) / 2
        hip_center_x = (left_hip.x + right_hip.x) / 2
        
        # 简化计算：肩膀与髋部中心的水平偏移作为侧弯指标
        # 实际应用中需要更精确的方法，如拟合脊柱曲线
        deviation = abs(shoulder_center_x - hip_center_x)
        
        # 将偏移转换为角度（简化估计）
        # 假设10%的偏移约等于10度的Cobb角
        cobb_angle = deviation * 100
        
        return cobb_angle
    except:
        return None


def calculate_q_angle(landmarks, gender='male'):
    """计算Q角（膝关节力线）"""
    try:
        # 获取关键点
        left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
        left_knee = landmarks[mp_pose.PoseLandmark.LEFT_KNEE]
        right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE]
        left_ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE]
        right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]
        
        # 使用右侧肢体进行计算
        # 近似髂前上棘位置（髋部外侧）
        class ASISPoint:
            def __init__(self, x, y):
                self.x = x
                self.y = y
        
        # 髂前上棘在髋部外侧约1cm
        asis_offset = 0.02  # 相对于图像宽度的偏移
        right_asis = ASISPoint(right_hip.x + asis_offset, right_hip.y)
        
        # 计算向量
        vec_ba = [(right_asis.x - right_knee.x), (right_asis.y - right_knee.y)]
        vec_bc = [(right_ankle.x - right_knee.x), (right_ankle.y - right_knee.y)]
        
        # 计算向量夹角
        dot_product = vec_ba[0] * vec_bc[0] + vec_ba[1] * vec_bc[1]
        mod_vec1 = math.sqrt(vec_ba[0]**2 + vec_ba[1]**2)
        mod_vec2 = math.sqrt(vec_bc[0]**2 + vec_bc[1]**2)
        
        if mod_vec1 * mod_vec2 == 0:
            return None
        
        cos_theta = dot_product / (mod_vec1 * mod_vec2)
        cos_theta = np.clip(cos_theta, -1, 1)
        theta = np.arccos(cos_theta)
        
        return np.degrees(theta)
    except:
        return None


def calculate_sagittal_alignment(landmarks, img_width):
    """计算矢状面力线偏移"""
    try:
        # 获取关键点
        left_ear = landmarks[mp_pose.PoseLandmark.LEFT_EAR]
        right_ear = landmarks[mp_pose.PoseLandmark.RIGHT_EAR]
        left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
        left_knee = landmarks[mp_pose.PoseLandmark.LEFT_KNEE]
        right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE]
        left_ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE]
        right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]
        
        # 计算中点
        ear_center_x = (left_ear.x + right_ear.x) / 2
        hip_center_x = (left_hip.x + right_hip.x) / 2
        knee_center_x = (left_knee.x + right_knee.x) / 2
        ankle_center_x = (left_ankle.x + right_ankle.x) / 2
        
        # 计算偏移量（cm）
        ear_offset = calculate_distance(
            type('obj', (object,), {'x': ear_center_x, 'y': 0}), 
            type('obj', (object,), {'x': ankle_center_x, 'y': 0}), 
            img_width
        )
        
        hip_offset = calculate_distance(
            type('obj', (object,), {'x': hip_center_x, 'y': 0}), 
            type('obj', (object,), {'x': ankle_center_x, 'y': 0}), 
            img_width
        )
        
        knee_offset = calculate_distance(
            type('obj', (object,), {'x': knee_center_x, 'y': 0}), 
            type('obj', (object,), {'x': ankle_center_x, 'y': 0}), 
            img_width
        )
        
        return {
            'ear_offset': abs(ear_offset),
            'hip_offset': abs(hip_offset),
            'knee_offset': abs(knee_offset)
        }
    except:
        return None


def calculate_pelvic_tilt(landmarks, img_height):
    """计算冠状面骨盆倾斜度"""
    try:
        left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
        
        # 计算高度差（像素）
        height_diff_pixels = abs(left_hip.y - right_hip.y) * img_height
        
        # 转换为厘米（假设1m身高约占图像高度的80%）
        cm_per_pixel = 100 / (img_height * 0.8)  # 100cm = 1m
        height_diff_cm = height_diff_pixels * cm_per_pixel
        
        return height_diff_cm
    except:
        return None


def calculate_cog_sway(landmark_history):
    """计算重心晃动幅度"""
    if len(landmark_history) < 10:
        return None
    
    try:
        # 计算每帧的重心位置
        cog_x_values = []
        cog_y_values = []
        
        for landmarks in landmark_history:
            # 使用双脚关键点计算重心
            left_ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE]
            right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]
            left_heel = landmarks[mp_pose.PoseLandmark.LEFT_HEEL]
            right_heel = landmarks[mp_pose.PoseLandmark.RIGHT_HEEL]
            left_foot_index = landmarks[mp_pose.PoseLandmark.LEFT_FOOT_INDEX]
            right_foot_index = landmarks[mp_pose.PoseLandmark.RIGHT_FOOT_INDEX]
            
            # 简化计算：使用脚踝和脚的关键点平均作为支撑面中心
            cog_x = (left_ankle.x + right_ankle.x + left_heel.x + right_heel.x + 
                    left_foot_index.x + right_foot_index.x) / 6
            cog_y = (left_ankle.y + right_ankle.y + left_heel.y + right_heel.y + 
                    left_foot_index.y + right_foot_index.y) / 6
            
            cog_x_values.append(cog_x)
            cog_y_values.append(cog_y)
        
        # 计算晃动幅度
        front_back_sway = max(cog_x_values) - min(cog_x_values)
        left_right_sway = max(cog_y_values) - min(cog_y_values)
        
        return {
            'front_back': front_back_sway,
            'left_right': left_right_sway
        }
    except:
        return None


def analyze_spinal_morphology(landmarks, image):
    """分析脊柱形态维度"""
    h, w, _ = image.shape
    assessments = []
    scores = []
    
    # 1. 颈椎矢状面曲度评估
    cervical_curvature = calculate_cervical_curvature(landmarks)
    if cervical_curvature is not None:
        # 颈椎曲度判定
        if HealthStandards.CERVICAL_CURVATURE_NORMAL[0] <= cervical_curvature <= HealthStandards.CERVICAL_CURVATURE_NORMAL[1]:
            cervical_status = "正常"
            cervical_color = (0, 255, 0)
            score = 100
        elif (HealthStandards.CERVICAL_CURVATURE_NORMAL[0] - 10) <= cervical_curvature <= (HealthStandards.CERVICAL_CURVATURE_NORMAL[1] + 10):
            cervical_status = "轻度异常"
            cervical_color = (0, 255, 255)
            score = 70
        elif (HealthStandards.CERVICAL_CURVATURE_NORMAL[0] - 15) <= cervical_curvature <= (HealthStandards.CERVICAL_CURVATURE_NORMAL[1] + 15):
            cervical_status = "中度异常"
            cervical_color = (0, 165, 255)
            score = 50
        else:
            cervical_status = "重度异常"
            cervical_color = (0, 0, 255)
            score = 30
        
        assessments.append(f"颈椎曲度: {cervical_status} ({cervical_curvature:.1f}°)")
        scores.append(score)
        
        # 绘制C2-C7参考线
        c2 = get_c2_position(landmarks)
        c7 = get_c7_position(landmarks)
        cv2.line(image,
                 (int(c2.x * w), int(c2.y * h)),
                 (int(c7.x * w), int(c7.y * h)),
                 cervical_color, 2)
    
    # 2. 脊柱侧弯评估
    scoliosis_angle = calculate_scoliosis_cobb(landmarks)
    if scoliosis_angle is not None:
        # 脊柱侧弯判定
        if scoliosis_angle < HealthStandards.SCOLIOSIS_NORMAL:
            scoliosis_status = "正常"
            scoliosis_color = (0, 255, 0)
            score = 100
        elif scoliosis_angle < 20:
            scoliosis_status = "轻度侧弯"
            scoliosis_color = (0, 255, 255)
            score = 70
        elif scoliosis_angle < 40:
            scoliosis_status = "中度侧弯"
            scoliosis_color = (0, 165, 255)
            score = 50
        else:
            scoliosis_status = "重度侧弯"
            scoliosis_color = (0, 0, 255)
            score = 30
        
        assessments.append(f"脊柱侧弯: {scoliosis_status} (Cobb角{scoliosis_angle:.1f}°)")
        scores.append(score)
    
    # 计算维度平均分
    dimension_score = sum(scores) / len(scores) if scores else 0
    
    return assessments, dimension_score


def analyze_joint_function(landmarks, image):
    """分析关节功能维度"""
    h, w, _ = image.shape
    assessments = []
    scores = []
    
    # 1. Q角评估
    q_angle = calculate_q_angle(landmarks)
    if q_angle is not None:
        # Q角判定（默认使用男性标准，实际应用中需要根据用户性别调整）
        if HealthStandards.Q_ANGLE_MALE_NORMAL[0] <= q_angle <= HealthStandards.Q_ANGLE_MALE_NORMAL[1]:
            q_status = "正常"
            q_color = (0, 255, 0)
            score = 100
        elif (HealthStandards.Q_ANGLE_MALE_NORMAL[0] - 2) <= q_angle <= (HealthStandards.Q_ANGLE_MALE_NORMAL[1] + 2):
            q_status = "轻度异常"
            q_color = (0, 255, 255)
            score = 70
        elif (HealthStandards.Q_ANGLE_MALE_NORMAL[0] - 4) <= q_angle <= (HealthStandards.Q_ANGLE_MALE_NORMAL[1] + 4):
            q_status = "中度异常"
            q_color = (0, 165, 255)
            score = 50
        else:
            q_status = "重度异常"
            q_color = (0, 0, 255)
            score = 30
        
        assessments.append(f"Q角: {q_status} ({q_angle:.1f}°)")
        scores.append(score)
        
        # 绘制Q角参考线
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
        right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE]
        right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]
        
        # 髂前上棘位置（近似）
        asis_offset = 0.02
        right_asis_x = right_hip.x + asis_offset
        right_asis_y = right_hip.y
        
        cv2.line(image,
                 (int(right_asis_x * w), int(right_asis_y * h)),
                 (int(right_knee.x * w), int(right_knee.y * h)),
                 q_color, 1)
        cv2.line(image,
                 (int(right_knee.x * w), int(right_knee.y * h)),
                 (int(right_ankle.x * w), int(right_ankle.y * h)),
                 q_color, 1)
    
    # 计算维度平均分
    dimension_score = sum(scores) / len(scores) if scores else 0
    
    return assessments, dimension_score


def analyze_body_alignment(landmarks, image):
    """分析身体力线维度"""
    h, w, _ = image.shape
    assessments = []
    scores = []
    
    # 1. 矢状面力线偏移评估
    sagittal_alignments = calculate_sagittal_alignment(landmarks, w)
    if sagittal_alignments is not None:
        # 评估各部位偏移
        if sagittal_alignments['ear_offset'] < HealthStandards.SAGITTAL_OFFSET_NORMAL:
            head_status = "正常"
            head_color = (0, 255, 0)
            head_score = 100
        elif sagittal_alignments['ear_offset'] < 4:
            head_status = "轻度前倾"
            head_color = (0, 255, 255)
            head_score = 70
        elif sagittal_alignments['ear_offset'] < 6:
            head_status = "中度前倾"
            head_color = (0, 165, 255)
            head_score = 50
        else:
            head_status = "严重前倾"
            head_color = (0, 0, 255)
            head_score = 30
        
        assessments.append(f"头部前倾: {head_status} ({sagittal_alignments['ear_offset']:.1f}cm)")
        
        if sagittal_alignments['hip_offset'] < HealthStandards.SAGITTAL_OFFSET_NORMAL:
            pelvis_status = "正常"
            pelvis_color = (0, 255, 0)
            pelvis_score = 100
        elif sagittal_alignments['hip_offset'] < 4:
            pelvis_status = "轻度前倾"
            pelvis_color = (0, 255, 255)
            pelvis_score = 70
        elif sagittal_alignments['hip_offset'] < 6:
            pelvis_status = "中度前倾"
            pelvis_color = (0, 165, 255)
            pelvis_score = 50
        else:
            pelvis_status = "严重前倾"
            pelvis_color = (0, 0, 255)
            pelvis_score = 30
        
        assessments.append(f"骨盆前倾: {pelvis_status} ({sagittal_alignments['hip_offset']:.1f}cm)")
        
        # 综合评分
        scores.append((head_score + pelvis_score) / 2)
    
    # 2. 冠状面骨盆倾斜评估
    pelvic_tilt = calculate_pelvic_tilt(landmarks, h)
    if pelvic_tilt is not None:
        # 骨盆倾斜判定
        if pelvic_tilt < HealthStandards.CORONAL_PELVIS_NORMAL:
            tilt_status = "正常"
            tilt_color = (0, 255, 0)
            score = 100
        elif pelvic_tilt < 2:
            tilt_status = "轻度倾斜"
            tilt_color = (0, 255, 255)
            score = 70
        elif pelvic_tilt < 3:
            tilt_status = "中度倾斜"
            tilt_color = (0, 165, 255)
            score = 50
        else:
            tilt_status = "严重倾斜"
            tilt_color = (0, 0, 255)
            score = 30
        
        assessments.append(f"骨盆倾斜: {tilt_status} ({pelvic_tilt:.1f}cm)")
        scores.append(score)
        
        # 绘制骨盆水平参考线
        left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
        right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
        avg_hip_y = (left_hip.y + right_hip.y) / 2 * h
        
        cv2.line(image,
                 (int(0.2 * w), int(avg_hip_y)),
                 (int(0.8 * w), int(avg_hip_y)),
                 (255, 255, 255), 1)
        
        # 绘制实际髋部位置
        cv2.circle(image,
                  (int(left_hip.x * w), int(left_hip.y * h)),
                  5, tilt_color, -1)
        cv2.circle(image,
                  (int(right_hip.x * w), int(right_hip.y * h)),
                  5, tilt_color, -1)
    
    # 计算维度平均分
    dimension_score = sum(scores) / len(scores) if scores else 0
    
    return assessments, dimension_score


def analyze_balance_capability(landmark_history):
    """分析平衡能力维度"""
    assessments = []
    scores = []
    
    # 计算重心晃动幅度
    cog_sway = calculate_cog_sway(landmark_history)
    if cog_sway is not None:
        # 转换晃动幅度为厘米（简化估算）
        front_back_cm = cog_sway['front_back'] * 100  # 假设图像宽度对应100cm
        left_right_cm = cog_sway['left_right'] * 100
        
        # 前后晃动评估
        if front_back_cm < HealthStandards.COG_SWAY_FRONT_BACK:
            fb_status = "正常"
            fb_score = 100
        elif front_back_cm < 5:
            fb_status = "轻度异常"
            fb_score = 70
        elif front_back_cm < 8:
            fb_status = "中度异常"
            fb_score = 50
        else:
            fb_status = "重度异常"
            fb_score = 30
        
        # 左右晃动评估
        if left_right_cm < HealthStandards.COG_SWAY_LEFT_RIGHT:
            lr_status = "正常"
            lr_score = 100
        elif left_right_cm < 3:
            lr_status = "轻度异常"
            lr_score = 70
        elif left_right_cm < 5:
            lr_status = "中度异常"
            lr_score = 50
        else:
            lr_status = "重度异常"
            lr_score = 30
        
        assessments.append(f"重心前后晃动: {fb_status} ({front_back_cm:.1f}cm)")
        assessments.append(f"重心左右晃动: {lr_status} ({left_right_cm:.1f}cm)")
        
        # 综合评分
        scores.append((fb_score + lr_score) / 2)
    
    # 计算维度平均分
    dimension_score = sum(scores) / len(scores) if scores else 0
    
    return assessments, dimension_score


def calculate_overall_score(spinal_score, joint_score, alignment_score, balance_score):
    """计算综合健康评分（根据文档中的权重分配）"""
    # 权重分配：脊柱(30%) > 关节(25%) > 力线(25%) > 平衡(20%)
    weights = [0.3, 0.25, 0.25, 0.2]
    scores = [spinal_score, joint_score, alignment_score, balance_score]
    
    # 计算加权平均分
    overall = sum(s * w for s, w in zip(scores, weights))
    
    return overall


def get_health_level(score):
    """根据分数获取健康等级"""
    if score >= 80:
        return "健康", (0, 255, 0)
    elif score >= 60:
        return "轻度异常", (0, 255, 255)
    elif score >= 40:
        return "中度异常", (0, 165, 255)
    else:
        return "重度异常", (0, 0, 255)


def analyze_posture(landmarks, image, landmark_history=None):
    """综合分析体态（四个核心维度）"""
    h, w, _ = image.shape
    all_assessments = []
    dimension_scores = {}
    
    # 1. 脊柱形态分析
    spinal_assessments, spinal_score = analyze_spinal_morphology(landmarks, image)
    all_assessments.extend(spinal_assessments)
    dimension_scores['spinal'] = spinal_score
    
    # 2. 关节功能分析
    joint_assessments, joint_score = analyze_joint_function(landmarks, image)
    all_assessments.extend(joint_assessments)
    dimension_scores['joint'] = joint_score
    
    # 3. 身体力线分析
    alignment_assessments, alignment_score = analyze_body_alignment(landmarks, image)
    all_assessments.extend(alignment_assessments)
    dimension_scores['alignment'] = alignment_score
    
    # 4. 平衡能力分析
    if landmark_history:
        balance_assessments, balance_score = analyze_balance_capability(landmark_history)
        all_assessments.extend(balance_assessments)
        dimension_scores['balance'] = balance_score
    else:
        balance_score = 0
    
    # 计算综合评分
    overall_score = calculate_overall_score(
        dimension_scores['spinal'], 
        dimension_scores['joint'], 
        dimension_scores['alignment'], 
        dimension_scores['balance']
    )
    
    # 获取健康等级
    health_level, health_color = get_health_level(overall_score)
    
    # 添加综合评估
    all_assessments.append(f"综合评分: {overall_score:.1f} 分 ({health_level})")
    
    return all_assessments, dimension_scores, overall_score, health_level


def put_chinese_text(img, text, position, font_size=20, color=(255, 255, 255)):
    """
    在OpenCV图像上绘制中文文本（使用PIL库）
    :param img: OpenCV图像（BGR格式）
    :param text: 要显示的中文文本
    :param position: 文本位置 (x, y)
    :param font_size: 字体大小
    :param color: 文本颜色 (B, G, R)
    :return: 处理后的图像
    """
    # 转换OpenCV图像为PIL图像（BGR->RGB）
    img_pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)

    # 加载中文字体（尝试多个可能的字体路径）
    font_paths = [
        "C:/Windows/Fonts/simhei.ttf",    # Windows黑体
        "C:/Windows/Fonts/msyh.ttc",     # Windows微软雅黑
        "C:/Windows/Fonts/simsun.ttc",   # Windows宋体
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",  # Linux文泉驿
        "/System/Library/Fonts/PingFang.ttc"  # Mac苹方
    ]
    
    font = None
    for path in font_paths:
        try:
            font = ImageFont.truetype(path, font_size)
            break
        except:
            continue
    
    if font is None:
        # 若所有字体加载失败，使用默认字体
        font = ImageFont.load_default()

    # 绘制文本
    draw.text(position, text, font=font, fill=(color[2], color[1], color[0]))  # PIL颜色为RGB

    # 转换回OpenCV格式（RGB->BGR）
    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)


def load_symptom_data():
    """加载症状-太极动作数据，并添加症状判定阈值和维度权重"""
    # 预定义的症状数据，包含阈值和维度权重
    # 根据MD文档中的标准进行症状判定
    symptom_data = {
        "颈椎曲度异常": {
            'movements': ["云手", "单鞭", "揽雀尾"],
            'mechanism': "颈椎矢状面曲度偏离正常范围(20°-40°)，可通过螺旋缠绕动作疏导气血，缓解肌肉紧张",
            'threshold': 40,  # 症状判定阈值（异常程度）
            'dimension_weights': {'spinal': 1.0},  # 主要关联脊柱维度
            'standard': "正常范围: 20°-40°，轻度异常: 10°-20°或40°-50°"
        },
        "脊柱侧弯": {
            'movements': ["站桩调正", "白鹤亮翅", "野马分鬃"],
            'mechanism': "Cobb角超过10°表示存在侧弯，通过对称性动作训练改善脊柱平衡",
            'threshold': 35,
            'dimension_weights': {'spinal': 0.9, 'alignment': 0.1},
            'standard': "正常: <10°，轻度: 10°-20°，中度: 20°-40°，重度: >40°"
        },
        "膝关节力线异常(Q角)": {
            'movements': ["马步桩", "弓步", "金鸡独立"],
            'mechanism': "Q角偏离正常范围(男11°-13°，女13°-15°)，可能导致膝关节应力不均",
            'threshold': 40,
            'dimension_weights': {'joint': 1.0},
            'standard': "男性正常: 11°-13°，女性正常: 13°-15°"
        },
        "头部前倾": {
            'movements': ["提手上势", "白鹤亮翅", "云手"],
            'mechanism': "耳垂与踝关节垂直线偏差超过2cm，通过调整头颈位置改善",
            'threshold': 35,
            'dimension_weights': {'alignment': 0.8, 'spinal': 0.2},
            'standard': "正常: <2cm，轻度: 2-4cm，中度: 4-6cm，重度: >6cm"
        },
        "骨盆前倾": {
            'movements': ["马步桩", "收胯归位", "搂膝拗步"],
            'mechanism': "髋关节与踝关节垂直线偏差超过2cm，通过核心训练调整骨盆位置",
            'threshold': 35,
            'dimension_weights': {'alignment': 0.7, 'spinal': 0.3},
            'standard': "正常: <2cm，轻度: 2-4cm，中度: 4-6cm，重度: >6cm"
        },
        "骨盆倾斜(左右不平)": {
            'movements': ["站桩调正", "野马分鬃", "单鞭"],
            'mechanism': "左右髋高度差超过1cm，通过对称性训练改善骨盆平衡",
            'threshold': 35,
            'dimension_weights': {'alignment': 1.0},
            'standard': "正常: <1cm，轻度: 1-2cm，中度: 2-3cm，重度: >3cm"
        },
        "平衡能力下降": {
            'movements': ["转身左右蹬脚", "左右下势独立", "金鸡独立"],
            'mechanism': "重心晃动幅度超标(前后>3cm或左右>2cm)，通过单腿站立训练提升稳定性",
            'threshold': 40,
            'dimension_weights': {'balance': 1.0},
            'standard': "前后晃动正常: <3cm，左右晃动正常: <2cm"
        },
        "整体体态不良": {
            'movements': ["起势", "收势", "太极步法"],
            'mechanism': "多维度评分偏低，通过基础太极动作全面改善体态",
            'threshold': 45,
            'dimension_weights': {'spinal': 0.3, 'joint': 0.25, 'alignment': 0.25, 'balance': 0.2},
            'standard': "综合评分: 健康≥80分，轻度异常60-79分，中度异常40-59分，重度异常<40分"
        },
        "协调能力不足": {
            'movements': ["左右野马分鬃", "玉女穿梭", "云手"],
            'mechanism': "多关节协调运动能力下降，通过复杂动作组合训练提高协调性",
            'threshold': 45,
            'dimension_weights': {'balance': 0.5, 'joint': 0.5},
            'standard': "需关节功能与平衡能力综合评估"
        },
        "下肢肌力不足": {
            'movements': ["马步桩", "弓步", "仆步"],
            'mechanism': "下肢支撑能力不足影响整体稳定性，通过下肢力量训练改善",
            'threshold': 40,
            'dimension_weights': {'balance': 0.6, 'alignment': 0.4},
            'standard': "单腿站立正常: >30秒"
        }
    }
    
    return symptom_data


def identify_symptoms(dimension_scores, overall_score, symptom_data):
    """
    根据分析结果识别可能的健康症状，使用加权算法
    基于MD文档中的量化标准进行判定
    """
    identified_symptoms = []
    
    # 将各维度得分转换为异常程度（分数越低，异常程度越高）
    abnormality_scores = {
        'spinal': 100 - dimension_scores.get('spinal', 0),
        'joint': 100 - dimension_scores.get('joint', 0),
        'alignment': 100 - dimension_scores.get('alignment', 0),
        'balance': 100 - dimension_scores.get('balance', 0)
    }
    
    # 遍历症状数据，计算每个症状的加权异常得分
    for symptom_name, data in symptom_data.items():
        # 计算该症状的综合异常得分
        weighted_score = 0
        total_weight = 0
        
        for dim, weight in data.get('dimension_weights', {}).items():
            if dim in abnormality_scores:
                weighted_score += abnormality_scores[dim] * weight
                total_weight += weight
        
        if total_weight > 0:
            weighted_score /= total_weight
            
            # 如果加权得分超过阈值，则判定为存在该症状
            threshold = data.get('threshold', 40)
            if weighted_score >= threshold:
                # 计算症状严重程度
                if weighted_score >= 70:
                    symptom_severity = "重度"
                elif weighted_score >= 55:
                    symptom_severity = "中度"
                else:
                    symptom_severity = "轻度"
                
                identified_symptoms.append({
                    'name': symptom_name,
                    'score': weighted_score,
                    'severity': symptom_severity,
                    'standard': data.get('standard', ''),
                    'mechanism': data.get('mechanism', ''),
                    'movements': data.get('movements', [])
                })
    
    # 按症状异常得分降序排序
    identified_symptoms.sort(key=lambda x: x['score'], reverse=True)
    
    # 根据总分确定整体严重程度
    if overall_score >= 80:
        overall_severity = "健康"
    elif overall_score >= 60:
        overall_severity = "轻度异常"
    elif overall_score >= 40:
        overall_severity = "中度异常"
    else:
        overall_severity = "重度异常"
    
    return identified_symptoms, overall_severity


def get_taiji_recommendations(identified_symptoms, symptom_data):
    """根据识别的症状获取太极动作推荐，优化推荐逻辑"""
    recommendations = []
    recommended_movements = set()  # 用于跟踪已推荐的动作，避免重复
    
    # 优先处理严重程度高的症状
    for symptom_info in identified_symptoms:
        symptom = symptom_info['name']
        
        # 优化：从identified_symptoms中提取完整信息，而不是重新查 symptom_data
        movements = symptom_info.get('movements', [])
        mechanism = symptom_info.get('mechanism', '')
        
        # 过滤掉已推荐的动作
        new_movements = [m for m in movements if m not in recommended_movements]
        
        if new_movements:  # 只有当有新动作时才添加推荐
            recommendations.append({
                'symptom': symptom,
                'severity': symptom_info['severity'],
                'score': symptom_info['score'],
                'movements': new_movements,
                'mechanism': mechanism
            })
            # 更新已推荐动作集合
            recommended_movements.update(new_movements)
    
    # 如果没有症状或推荐，提供通用建议
    if not recommendations:
        recommendations.append({
            'symptom': "日常保健",
            'severity': "无",
            'score': 0,
            'movements': ["基本站桩", "云手", "起势", "野马分鬃"],
            'mechanism': "体态状况良好，这些基础动作有助于保持整体体态、平衡能力和关节灵活性"
        })
    
    return recommendations


# 保存健康数据到数据库
def save_health_data(user_id, overall_score, spine_score, joint_score, alignment_score, balance_score, symptoms, recommendations):
    try:
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        analysis_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        symptoms_str = ",".join(symptoms) if symptoms else ""
        
        # 简化recommendations的存储，只存动作列表
        rec_movements = []
        for rec in recommendations:
            rec_movements.extend(rec['movements'])
        recommendations_str = ",".join(set(rec_movements))
        
        # 创建表如果不存在
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS health_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            analysis_time TEXT,
            overall_score REAL,
            spine_score REAL,
            joint_score REAL,
            alignment_score REAL,
            balance_score REAL,
            symptoms TEXT,
            recommendations TEXT
        )
        ''')
        
        cursor.execute(
            "INSERT INTO health_records (user_id, analysis_time, overall_score, spine_score, joint_score, alignment_score, balance_score, symptoms, recommendations) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (user_id, analysis_time, overall_score, spine_score, joint_score, alignment_score, balance_score, symptoms_str, recommendations_str)
        )
        conn.commit()
        conn.close()
        print(f"健康数据已保存到用户ID: {user_id}")
        return True
    except Exception as e:
        print(f"保存数据时出错: {e}")
        return False


# 创建结果展示窗口（优化版本）
def show_results_window(user_id, final_results):
    """
    显示专门的分析结果窗口，包含综合评分页面和病症分析页面
    支持通过"下一页"按钮切换，界面采用卡片式设计
    """
    # 窗口尺寸
    WINDOW_WIDTH = 900
    WINDOW_HEIGHT = 700
    
    # 创建结果窗口
    cv2.namedWindow('太极健康系统 - 分析结果', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('太极健康系统 - 分析结果', WINDOW_WIDTH, WINDOW_HEIGHT)
    
    # 加载症状数据
    symptom_data = load_symptom_data()
    
    # 识别症状
    identified_symptoms, overall_severity = identify_symptoms(
        final_results['dimension_scores'], 
        final_results['overall_score'], 
        symptom_data
    )
    
    # 获取推荐动作
    recommendations = get_taiji_recommendations(identified_symptoms, symptom_data)
    
    # 页面状态：'score' 综合评分页面，'symptom' 病症分析页面
    page_state = {'current': 'score'}
    
    # 颜色定义
    COLORS = {
        'bg': (240, 240, 240),           # 背景色 (浅灰色)
        'header_bg': (200, 100, 50),     # 标题栏背景 (深蓝色/主题色)
        'title': (255, 255, 255),        # 标题颜色 (白色)
        'subtitle': (100, 100, 100),     # 副标题颜色 (灰色)
        'text': (50, 50, 50),            # 正文颜色 (深灰)
        'green': (0, 160, 0),            # 健康/正常 (深绿)
        'yellow': (0, 200, 200),         # 轻度异常 (青色/黄绿)
        'orange': (0, 120, 200),         # 中度异常 (橙色)
        'red': (0, 0, 200),              # 重度异常 (红色)
        'btn_nav': (180, 50, 50),        # 导航按钮 (主题红)
        'btn_exit': (150, 150, 150),     # 退出按钮 (中灰)
        'white': (255, 255, 255),
        'card_bg': (255, 255, 255),      # 卡片背景 (白色)
        'border': (200, 200, 200)        # 边框颜色 (浅灰)
    }
    
    def get_score_color(score):
        """根据分数返回对应颜色"""
        if score >= 80:
            return COLORS['green']
        elif score >= 60:
            return COLORS['yellow']
        elif score >= 40:
            return COLORS['orange']
        else:
            return COLORS['red']
    
    def get_severity_color(severity):
        """根据严重程度返回对应颜色"""
        severity_colors = {
            '健康': COLORS['green'],
            '正常': COLORS['green'],
            '轻度': COLORS['yellow'],
            '轻度异常': COLORS['yellow'],
            '中度': COLORS['orange'],
            '中度异常': COLORS['orange'],
            '重度': COLORS['red'],
            '重度异常': COLORS['red'],
            '无': COLORS['green']
        }
        return severity_colors.get(severity, COLORS['text'])
    
    def draw_rounded_rect(img, pt1, pt2, color, radius=10, thickness=-1, border_color=None, border_thickness=1):
        """绘制圆角矩形"""
        x1, y1 = pt1
        x2, y2 = pt2
        
        # 填充
        if thickness == -1:
            cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
            cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)
            cv2.circle(img, (x1 + radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x1 + radius, y2 - radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y2 - radius), radius, color, -1)
        
        # 边框
        if border_color and border_thickness > 0:
            color = border_color
            thickness = border_thickness
            # 上下两条线
            cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thickness)
            cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thickness)
            # 左右两条线
            cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thickness)
            cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thickness)
            # 四个角
            cv2.ellipse(img, (x1 + radius, y1 + radius), (radius, radius), 180, 0, 90, color, thickness)
            cv2.ellipse(img, (x2 - radius, y1 + radius), (radius, radius), 270, 0, 90, color, thickness)
            cv2.ellipse(img, (x1 + radius, y2 - radius), (radius, radius), 90, 0, 90, color, thickness)
            cv2.ellipse(img, (x2 - radius, y2 - radius), (radius, radius), 0, 0, 90, color, thickness)

    
    def draw_score_page():
        """绘制综合评分页面"""
        img = np.ones((WINDOW_HEIGHT, WINDOW_WIDTH, 3), dtype=np.uint8)
        img[:] = COLORS['bg']
        
        # 绘制顶部标题栏
        cv2.rectangle(img, (0, 0), (WINDOW_WIDTH, 60), COLORS['header_bg'], -1)
        img = put_chinese_text(img, "太极健康系统 - 综合评估报告", (200, 35), font_size=26, color=COLORS['white'])
        img = put_chinese_text(img, "综合评分页 (1/2)", (WINDOW_WIDTH - 150, 35), font_size=14, color=COLORS['white'])
        
        # 主内容区域
        y_pos = 90
        
        # 综合评分卡片
        card_w = WINDOW_WIDTH - 100
        draw_rounded_rect(img, (50, y_pos), (50 + card_w, y_pos + 130), COLORS['card_bg'], radius=15, 
                          border_color=COLORS['border'], border_thickness=1)
        
        # 综合评分标题
        img = put_chinese_text(img, "总体健康指数", (70, y_pos + 30), font_size=18, color=COLORS['header_bg'])
        
        # 大号评分数字
        score = final_results['overall_score']
        score_color = get_score_color(score)
        
        img = put_chinese_text(img, f"{score:.1f}", (card_w // 2 - 50, y_pos + 70), font_size=56, color=score_color)
        img = put_chinese_text(img, "分", (card_w // 2 + 60, y_pos + 90), font_size=24, color=COLORS['text'])
        
        # 健康等级
        level_text = f"健康等级: {final_results['health_level']}"
        level_color = get_severity_color(final_results['health_level'])
        img = put_chinese_text(img, level_text, (card_w // 2 + 150, y_pos + 90), 
                              font_size=22, color=level_color)
        
        y_pos += 160
        
        # 四维度评分详情
        img = put_chinese_text(img, "核心维度分析", (70, y_pos), font_size=18, color=COLORS['header_bg'])
        y_pos += 40
        
        # 维度评分卡片区域
        dimensions = [
            ('脊柱形态', 'spinal', '30%', '颈椎曲度、脊柱侧弯'),
            ('关节功能', 'joint', '25%', 'Q角(膝关节力线)'),
            ('身体力线', 'alignment', '25%', '矢状面偏移、骨盆倾斜'),
            ('平衡能力', 'balance', '20%', '重心晃动幅度')
        ]
        
        card_w_dim = (WINDOW_WIDTH - 140) // 2
        card_h_dim = 130
        
        for i, (name, key, weight, desc) in enumerate(dimensions):
            row = i // 2
            col = i % 2
            x = 70 + col * (card_w_dim + 20)
            y = y_pos + row * (card_h_dim + 20)
            
            # 绘制卡片背景
            draw_rounded_rect(img, (x, y), (x + card_w_dim, y + card_h_dim), COLORS['card_bg'], radius=10)
            draw_rounded_rect(img, (x, y), (x + card_w_dim, y + card_h_dim), (0, 0, 0), radius=10, thickness=1, border_color=COLORS['border'])
            
            # 维度名称和权重
            img = put_chinese_text(img, f"{name} ({weight})", (x + 15, y + 25), font_size=16, color=COLORS['text'])
            
            # 分数
            dim_score = final_results['dimension_scores'].get(key, 0)
            dim_color = get_score_color(dim_score)
            img = put_chinese_text(img, f"{dim_score:.1f}分", (x + 15, y + 60), font_size=28, color=dim_color)
            
            # 进度条
            bar_x = x + 15
            bar_y = y + 100
            bar_width = card_w_dim - 30
            bar_height = 15
            
            cv2.rectangle(img, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (220, 220, 220), -1)
            fill_width = int(bar_width * dim_score / 100)
            cv2.rectangle(img, (bar_x, bar_y), (bar_x + fill_width, bar_y + bar_height), dim_color, -1)
            
            # 评估指标说明
            img = put_chinese_text(img, desc, (bar_x, bar_y - 20), font_size=11, color=COLORS['subtitle'])

        y_pos += 2 * (card_h_dim + 20)
        
        # 底部导航按钮
        # 退出按钮
        btn_exit_x1, btn_exit_y1 = 50, WINDOW_HEIGHT - 70
        btn_exit_x2, btn_exit_y2 = 180, WINDOW_HEIGHT - 30
        draw_rounded_rect(img, (btn_exit_x1, btn_exit_y1), (btn_exit_x2, btn_exit_y2), COLORS['btn_exit'], radius=8)
        img = put_chinese_text(img, "退出系统", (btn_exit_x1 + 25, btn_exit_y1 + 28), font_size=16, color=COLORS['white'])
        
        # 下一页按钮
        btn_next_x1, btn_next_y1 = WINDOW_WIDTH - 180, WINDOW_HEIGHT - 70
        btn_next_x2, btn_next_y2 = WINDOW_WIDTH - 50, WINDOW_HEIGHT - 30
        draw_rounded_rect(img, (btn_next_x1, btn_next_y1), (btn_next_x2, btn_next_y2), COLORS['btn_nav'], radius=8)
        img = put_chinese_text(img, "查看病症分析 →", (btn_next_x1 + 15, btn_next_y1 + 28), font_size=16, color=COLORS['white'])
        
        return img
    
    def draw_symptom_page():
        """绘制病症分析页面"""
        img = np.ones((WINDOW_HEIGHT, WINDOW_WIDTH, 3), dtype=np.uint8)
        img[:] = COLORS['bg']
        
        # 绘制顶部标题栏
        cv2.rectangle(img, (0, 0), (WINDOW_WIDTH, 60), COLORS['header_bg'], -1)
        img = put_chinese_text(img, "太极健康系统 - 病症分析与太极推荐", (200, 35), font_size=26, color=COLORS['white'])
        img = put_chinese_text(img, "病症分析页 (2/2)", (WINDOW_WIDTH - 150, 35), font_size=14, color=COLORS['white'])
        
        y_pos = 90
        
        # 整体评估卡片
        draw_rounded_rect(img, (50, y_pos), (WINDOW_WIDTH - 50, y_pos + 50), COLORS['card_bg'], radius=10)
        draw_rounded_rect(img, (50, y_pos), (WINDOW_WIDTH - 50, y_pos + 50), (0, 0, 0), radius=10, thickness=1, border_color=COLORS['border'])
        
        img = put_chinese_text(img, f"整体体态评估: ", (70, y_pos + 30), font_size=16, color=COLORS['text'])
        img = put_chinese_text(img, overall_severity, (250, y_pos + 30), font_size=18, color=get_severity_color(overall_severity))
        
        y_pos += 70
        
        # 症状列表区域
        max_display = 4
        display_recommendations = recommendations[:max_display]
        
        if display_recommendations:
            img = put_chinese_text(img, "重点关注问题与太极改善方案", (70, y_pos - 10), font_size=18, color=COLORS['header_bg'])
            y_pos += 20
            
            for i, rec in enumerate(display_recommendations):
                # 症状卡片
                card_height = 140
                card_y = y_pos + i * (card_height + 15)
                
                # 卡片背景
                draw_rounded_rect(img, (50, card_y), (WINDOW_WIDTH - 50, card_y + card_height), COLORS['card_bg'], radius=10)
                draw_rounded_rect(img, (50, card_y), (WINDOW_WIDTH - 50, card_y + card_height), (0, 0, 0), radius=10, thickness=1, border_color=COLORS['border'])
                
                # 左侧严重程度指示条
                severity_color = get_severity_color(rec['severity'])
                cv2.rectangle(img, (50, card_y), (60, card_y + card_height), severity_color, -1)
                
                # 症状名称和严重程度 (第一行)
                img = put_chinese_text(img, f"问题: {rec['symptom']}", (75, card_y + 25), font_size=18, color=COLORS['text'])
                img = put_chinese_text(img, f"严重程度: {rec['severity']}", (400, card_y + 25), font_size=16, color=severity_color)
                img = put_chinese_text(img, f"异常指数: {rec['score']:.1f}", (WINDOW_WIDTH - 200, card_y + 25), font_size=14, color=COLORS['subtitle'])
                
                # 推荐动作 (第二行)
                movements_text = "、".join(rec['movements'])
                img = put_chinese_text(img, f"太极推荐: {movements_text}", (75, card_y + 60), font_size=14, color=COLORS['green'])
                
                # 改善机制 (第三行)
                mechanism = rec.get('mechanism', '暂无详细机制说明')
                if len(mechanism) > 70:
                    mechanism = mechanism[:70] + "..."
                img = put_chinese_text(img, f"改善机制: {mechanism}", (75, card_y + 85), font_size=12, color=COLORS['subtitle'])
                
                # 判定标准 (第四行)
                standard = symptom_data.get(rec['symptom'], {}).get('standard', '无')
                if len(standard) > 70:
                    standard = standard[:70] + "..."
                img = put_chinese_text(img, f"判定标准: {standard}", (75, card_y + 110), font_size=11, color=COLORS['subtitle'])

        else:
            # 无症状时的保健建议卡片
            card_y = y_pos + 10
            draw_rounded_rect(img, (50, card_y), (WINDOW_WIDTH - 50, card_y + 150), COLORS['card_bg'], radius=10)
            draw_rounded_rect(img, (50, card_y), (WINDOW_WIDTH - 50, card_y + 150), (0, 0, 0), radius=10, thickness=1, border_color=COLORS['border'])
            cv2.rectangle(img, (50, card_y), (60, card_y + 150), COLORS['green'], -1)
            
            img = put_chinese_text(img, "✓ 体态状况良好，建议日常保健", (75, card_y + 30), font_size=18, color=COLORS['green'])
            img = put_chinese_text(img, "推荐太极动作: 基本站桩、云手、起势、野马分鬃", (75, card_y + 65), font_size=14, color=COLORS['text'])
            img = put_chinese_text(img, "这些基础动作有助于保持整体体态、平衡能力和关节灵活性。", (75, card_y + 90), font_size=12, color=COLORS['subtitle'])
            img = put_chinese_text(img, "建议每日练习，持续改善身体机能。", (75, card_y + 115), font_size=12, color=COLORS['subtitle'])

        # 底部导航按钮
        # 退出按钮
        btn_exit_x1, btn_exit_y1 = 50, WINDOW_HEIGHT - 70
        btn_exit_x2, btn_exit_y2 = 180, WINDOW_HEIGHT - 30
        draw_rounded_rect(img, (btn_exit_x1, btn_exit_y1), (btn_exit_x2, btn_exit_y2), COLORS['btn_exit'], radius=8)
        img = put_chinese_text(img, "退出系统", (btn_exit_x1 + 25, btn_exit_y1 + 28), font_size=16, color=COLORS['white'])
        
        # 上一页按钮
        btn_prev_x1, btn_prev_y1 = WINDOW_WIDTH - 180, WINDOW_HEIGHT - 70
        btn_prev_x2, btn_prev_y2 = WINDOW_WIDTH - 50, WINDOW_HEIGHT - 30
        draw_rounded_rect(img, (btn_prev_x1, btn_prev_y1), (btn_prev_x2, btn_prev_y2), COLORS['btn_nav'], radius=8)
        img = put_chinese_text(img, "← 返回评分页", (btn_prev_x1 + 15, btn_prev_y1 + 28), font_size=16, color=COLORS['white'])
        
        return img
    
    def draw_current_page():
        """根据当前状态绘制页面"""
        if page_state['current'] == 'score':
            return draw_score_page()
        else:
            return draw_symptom_page()
    
    # 鼠标点击回调函数
    def mouse_callback(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            # 检查导航按钮（右下角）
            btn_nav_x1, btn_nav_y1 = WINDOW_WIDTH - 180, WINDOW_HEIGHT - 70
            btn_nav_x2, btn_nav_y2 = WINDOW_WIDTH - 50, WINDOW_HEIGHT - 30
            
            if btn_nav_x1 <= x <= btn_nav_x2 and btn_nav_y1 <= y <= btn_nav_y2:
                # 切换页面
                if page_state['current'] == 'score':
                    page_state['current'] = 'symptom'
                else:
                    page_state['current'] = 'score'
                
                result_img = draw_current_page()
                cv2.imshow('太极健康系统 - 分析结果', result_img)
            
            # 检查退出按钮（左下角）
            btn_exit_x1, btn_exit_y1 = 50, WINDOW_HEIGHT - 70
            btn_exit_x2, btn_exit_y2 = 180, WINDOW_HEIGHT - 30
            
            if btn_exit_x1 <= x <= btn_exit_x2 and btn_exit_y1 <= y <= btn_exit_y2:
                cv2.destroyWindow('太极健康系统 - 分析结果')
    
    # 注册鼠标回调
    cv2.setMouseCallback('太极健康系统 - 分析结果', mouse_callback)
    
    # 初始绘制
    result_img = draw_current_page()
    cv2.imshow('太极健康系统 - 分析结果', result_img)
    
    # 保存健康数据（如果是登录用户）
    if user_id > 0:
        symptom_names = [s['name'] for s in identified_symptoms]
        save_health_data(
            user_id,
            final_results['overall_score'],
            final_results['dimension_scores']['spinal'],
            final_results['dimension_scores']['joint'],
            final_results['dimension_scores']['alignment'],
            final_results['dimension_scores']['balance'],
            symptom_names,
            recommendations
        )
    
    # 显示窗口直到退出
    while True:
        try:
            if cv2.getWindowProperty('太极健康系统 - 分析结果', cv2.WND_PROP_VISIBLE) < 1:
                break
        except:
            break
        
        key = cv2.waitKey(10)
        if key == 27:  # ESC键退出
            break
        elif key == ord('n') or key == ord('N'):  # N键切换页面
            if page_state['current'] == 'score':
                page_state['current'] = 'symptom'
            else:
                page_state['current'] = 'score'
            result_img = draw_current_page()
            cv2.imshow('太极健康系统 - 分析结果', result_img)
    
    cv2.destroyAllWindows()


# 主程序
def main():
    # 从命令行参数获取用户ID，如果没有提供则使用默认值0（访客模式）
    user_id = 0
    if len(sys.argv) > 1:
        try:
            user_id = int(sys.argv[1])
            print(f"当前登录用户ID: {user_id}")
        except ValueError:
            print("无效的用户ID，使用访客模式")
    
    cap = cv2.VideoCapture(0)
    
    # 初始化历史关键点记录（用于平衡分析）
    landmark_history = []
    max_history_length = 30  # 约1秒的历史记录（30fps）
    
    # 分析状态标志
    is_analyzing = False
    final_results = None
    analysis_completed = False
    
    # 计时变量
    start_time = 0
    analysis_duration = 0
    
    while cap.isOpened():
        success, image = cap.read()
        if not success:
            continue

        # 镜像翻转图像，使显示更直观
        image = cv2.flip(image, 1)
        
        # 处理图像
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = pose.process(image_rgb)

        if results.pose_landmarks:
            # 绘制骨骼点
            mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style())
            
            # 保存历史关键点（用于平衡分析）
            landmark_history.append(results.pose_landmarks.landmark)
            if len(landmark_history) > max_history_length:
                landmark_history.pop(0)
            
            # 开始分析
            if not is_analyzing and not analysis_completed:
                # 显示提示信息
                image = put_chinese_text(image, "请保持站立姿势，准备开始分析...", (10, 30), font_size=16, color=(0, 255, 255))
                image = put_chinese_text(image, "按 'A' 键开始分析，按 'ESC' 退出", (10, 60), font_size=14, color=(255, 255, 255))
            elif is_analyzing:
                # 进行体态分析
                assessments, dimension_scores, overall_score, health_level = analyze_posture(
                    results.pose_landmarks.landmark, 
                    image, 
                    landmark_history
                )
                
                # 更新分析结果
                final_results = {
                    'assessments': assessments,
                    'dimension_scores': dimension_scores,
                    'overall_score': overall_score,
                    'health_level': health_level
                }
                
                # 显示评估结果 - 只显示核心评估和综合评分
                y_offset = 30
                for assessment in assessments:
                    # 根据内容设置不同颜色
                    color = (255, 255, 255)
                    if "正常" in assessment:
                        color = (0, 255, 0)
                    elif "轻度" in assessment:
                        color = (0, 255, 255)
                    elif "中度" in assessment:
                        color = (0, 165, 255)
                    elif "重度" in assessment:
                        color = (0, 0, 255)
                    
                    image = put_chinese_text(image, assessment, (10, y_offset), font_size=12, color=color)
                    y_offset += 25
                
                # 显示分析时间
                current_time = time.time()
                elapsed = current_time - start_time
                image = put_chinese_text(image, f"分析时间: {elapsed:.1f}秒", (10, y_offset + 10), font_size=12, color=(255, 255, 255))
                
                # 自动结束分析（10秒后）
                if elapsed > 10:
                    is_analyzing = False
                    analysis_completed = True
                    
                    # 显示分析完成提示
                    image = put_chinese_text(image, "分析完成！按任意键查看详细结果...", (100, 200), font_size=20, color=(0, 255, 0))
            elif analysis_completed:
                # 分析完成后显示提示
                image = put_chinese_text(image, "分析完成！按任意键查看详细结果...", (100, 200), font_size=20, color=(0, 255, 0))
                image = put_chinese_text(image, "按 'ESC' 退出", (10, 60), font_size=14, color=(255, 255, 255))
        
        # 显示说明文字
        if not is_analyzing:
            image = put_chinese_text(image, "全方位体态评估系统 v2.0", (image.shape[1] - 220, 30), font_size=14, color=(0, 255, 0))
            if user_id > 0:
                image = put_chinese_text(image, f"用户ID: {user_id}", (image.shape[1] - 150, 60), font_size=12, color=(255, 255, 255))
            else:
                image = put_chinese_text(image, "访客模式", (image.shape[1] - 120, 60), font_size=12, color=(255, 255, 255))
        
        # 显示窗口
        cv2.imshow('全方位体态评估系统', image)
        
        # 键盘控制
        key = cv2.waitKey(5) & 0xFF
        if key == 27:  # ESC键退出
            break
        elif key == ord('a') or key == ord('A'):  # A键开始分析
            if not is_analyzing and not analysis_completed:
                is_analyzing = True
                start_time = time.time()
                landmark_history = []  # 重置历史记录
        elif key != 255 and analysis_completed and final_results:  # 任意键显示结果窗口
            # 关闭摄像头窗口
            cap.release()
            cv2.destroyWindow('全方位体态评估系统')
            
            # 显示结果窗口
            show_results_window(user_id, final_results)
            break
    
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
