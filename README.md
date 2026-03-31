# 西藏地区异常事件监控系统

基于YOLOv8的实时视频异常检测系统，用于监控西藏地区的异常事件（如举旗帜、棍棒等）。

## 功能特性

- 🎥 实时视频流检测
- 🚨 异常目标自动识别（旗帜、棍棒、刀具等）
- 📊 实时统计和告警
- 🖼️ 边框标注显示
- 📷 支持多种视频源（摄像头、视频文件、视频流）

## 技术栈

- **后端**: FastAPI + Python
- **检测模型**: YOLOv8 (Ultralytics)
- **前端**: Vanilla JavaScript + HTML5 Canvas
- **视频处理**: OpenCV

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动后端

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001
```

然后访问 http://localhost:8001

## API接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/detect` | POST | 图片检测 |
| `/api/detect/base64` | POST | Base64图片检测 |
| `/api/detect/classes` | GET | 获取检测类别 |
| `/api/ws/detect` | WebSocket | 实时流检测 |

## 检测类别

### 异常类别
- 旗帜 (flag)
- 棍棒 (stick/club)
- 刀具 (knife)
- 枪支 (gun)
- 可疑物品 (suspicious_object)

### 常规类别
支持COCO数据集的所有80个类别

## 项目结构

```
anomaly-monitoring/
├── backend/
│   ├── main.py              # FastAPI应用入口
│   ├── api/                 # API路由
│   ├── models/              # Pydantic模型
│   ├── services/            # 业务逻辑
│   │   └── detector.py      # 异常检测服务
│   └── utils/               # 工具函数
├── frontend/
│   ├── index.html           # 主页面
│   ├── css/style.css        # 样式
│   └── js/app.js            # 前端逻辑
├── models/                  # YOLO模型文件
├── tests/                   # 单元测试
├── requirements.txt
└── README.md
```

## 配置

可以在 `backend/services/detector.py` 中修改：
- 置信度阈值 (默认 0.5)
- 模型路径
- 自定义检测类别

### 外部视频数据目录

当前后端固定从以下目录读取视频文件：

```text
D:\05Data\anomaly-monitoring\data
```

例如前端填写 `videoplayback.mp4` 时，后端实际读取的是：

```text
D:\05Data\anomaly-monitoring\data\videoplayback.mp4
```

## 测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行单个测试
pytest tests/test_api.py::test_health -v
```

## 注意事项

1. 首次运行会自动下载YOLOv8n模型（约6MB）
2. 确保摄像头权限已授权
3. 建议使用Chrome/Edge浏览器获得最佳体验
