# Git 上传指南

## 步骤 1: 初始化 Git 仓库

```powershell
# 进入项目目录
cd d:\1sempolyu\CV\project\addmore\models\research\object_detection

# 初始化 Git 仓库
git init

# 添加所有文件（.gitignore 会自动排除不需要的文件）
git add .

# 查看将要提交的文件
git status

# 提交到本地仓库
git commit -m "Initial commit: Blind Assistance System"
```

## 步骤 2: 在 GitHub 创建远程仓库

1. 登录 GitHub (https://github.com)
2. 点击右上角 "+" → "New repository"
3. 填写仓库信息：
   - Repository name: `blind-assistance-system` (或您喜欢的名称)
   - Description: "基于深度学习的视障辅助系统"
   - 选择 Public 或 Private
   - **不要**勾选 "Initialize with README" (因为我们已经有了)
4. 点击 "Create repository"

## 步骤 3: 连接远程仓库并推送

```powershell
# 添加远程仓库（替换 yourusername 为您的 GitHub 用户名）
git remote add origin https://github.com/yourusername/blind-assistance-system.git

# 查看远程仓库
git remote -v

# 推送到 GitHub（第一次推送）
git branch -M main
git push -u origin main
```

## 步骤 4: 后续更新

```powershell
# 添加修改的文件
git add .

# 提交更改
git commit -m "描述您的更改"

# 推送到 GitHub
git push
```

## 📋 需要上传的关键文件

### ✅ 必须上传:
- `*.py` - 所有 Python 源代码
- `requirements.txt` - Python 依赖
- `environment.yml` - Conda 环境配置
- `README_CN.md` - 中文说明文档
- `.gitignore` - Git 忽略规则
- `backend/` - 后端代码和配置
- `configs/` - TensorFlow 配置文件
- `anchor_generators/`, `box_coders/`, `builders/` 等核心代码目录

### ❌ 不要上传 (已在 .gitignore 中):
- `__pycache__/` - Python 缓存
- `.vscode/` - IDE 配置
- `*.pth`, `*.tar.gz` - 大型模型文件
- `ssd_mobilenet_*/` - 预训练模型目录
- `OUTPUT FILES/` - 输出文件
- `TESTING RESULTS/` - 测试结果
- `*.log` - 日志文件

## 🔑 使用 SSH (推荐)

如果频繁推送，建议配置 SSH 密钥：

```powershell
# 生成 SSH 密钥（如果还没有）
ssh-keygen -t ed25519 -C "your_email@example.com"

# 查看公钥
cat ~/.ssh/id_ed25519.pub

# 复制公钥到 GitHub:
# Settings → SSH and GPG keys → New SSH key
```

然后使用 SSH URL:
```powershell
git remote set-url origin git@github.com:yourusername/blind-assistance-system.git
```

## 📝 提交信息规范

建议使用清晰的提交信息：

```powershell
git commit -m "feat: 添加物体检测功能"
git commit -m "fix: 修复摄像头初始化问题"
git commit -m "docs: 更新安装文档"
git commit -m "refactor: 重构 OCR 模块"
```

## ⚠️ 注意事项

1. **大文件处理**: 模型文件很大，不要上传到 GitHub
   - 在 README 中提供下载链接
   - 或使用 Git LFS (Large File Storage)

2. **私密信息**: 确保不上传：
   - API 密钥
   - 数据库密码
   - 个人配置文件

3. **检查 .gitignore**: 推送前确认敏感文件已被排除
   ```powershell
   git status
   ```

## 🔄 克隆项目到新环境

其他人可以这样使用您的项目：

```powershell
# 克隆仓库
git clone https://github.com/yourusername/blind-assistance-system.git
cd blind-assistance-system

# 创建 conda 环境
conda env create -f environment.yml

# 激活环境
conda activate assistive-blind

# 下载模型文件（按照 README 说明）

# 运行项目
python backend/app_full.py
```

## 🆘 常见问题

### 问题 1: 推送时要求输入用户名密码
**解决**: 使用 Personal Access Token 或配置 SSH

### 问题 2: 文件太大无法推送
**解决**: 检查 .gitignore，移除大文件

### 问题 3: 推送被拒绝
```powershell
# 先拉取远程更改
git pull origin main --rebase

# 再推送
git push
```

---

**准备好了吗？开始上传您的项目到 GitHub！** 🚀
