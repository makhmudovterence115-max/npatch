import os
import shutil

# ================= 自定义映射区域 =================
# 左边是旧包名，右边是您想要的新包名
# 建议保持区分，例如 core 和 manager 使用不同的后缀
PACKAGE_MAPPINGS = {
    "org.lsposed.lspd": "com.atlas.revised",
    
    "org.lsposed.npatch": "com.atlas.patch",
    
    "org.lsposed.lspatch": "com.atlas.lspatch",
}

# 扫描根目录
TARGET_DIR = "."
# ================================================

def replace_content(content, mappings):
    modified = False
    new_content = content
    
    for old_pkg, new_pkg in mappings.items():
        # 1. 准备各种格式
        old_path = old_pkg.replace('.', '/')
        new_path = new_pkg.replace('.', '/')
        old_jni = "Java_" + old_pkg.replace('.', '_')
        new_jni = "Java_" + new_pkg.replace('.', '_')
        
        # 2. 执行替换
        # 包名 (package a.b.c)
        if old_pkg in new_content:
            new_content = new_content.replace(old_pkg, new_pkg)
            modified = True
            
        # 路径 (Lorg/lsposed/...)
        if old_path in new_content:
            new_content = new_content.replace(old_path, new_path)
            modified = True
            
        # JNI 方法名 (Java_org_lsposed_...)
        if old_jni in new_content:
            new_content = new_content.replace(old_jni, new_jni)
            modified = True
            
    return new_content, modified

def process_files(root_dir):
    print(f"[*] 开始内容替换...")
    count = 0
    # 排除构建目录
    exclude_dirs = {'.git', '.idea', 'build', 'gradle', '.gradle'}
    
    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in exclude_dirs]
        
        for filename in filenames:
            if not filename.lower().endswith(('.java', '.kt', '.c', '.cpp', '.h', '.xml', '.gradle', '.kts', '.aidl', '.pro', '.properties')):
                continue
            
            # 跳过脚本自己
            if filename.endswith("rename.py"): continue

            file_path = os.path.join(dirpath, filename)
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                new_content, modified = replace_content(content, PACKAGE_MAPPINGS)
                
                if modified:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print(f"    [修改] {filename}")
                    count += 1
            except Exception as e:
                print(f"    [错误] {filename}: {e}")
                
    print(f"[*] 内容替换完成，共修改 {count} 个文件。\n")

def move_directories(root_dir):
    print("[*] 开始调整文件夹结构...")
    
    # 对每个映射分别处理目录移动
    # 注意：需要按路径长度排序，优先处理长路径，防止父目录被重命名后找不到子目录
    sorted_mappings = sorted(PACKAGE_MAPPINGS.items(), key=lambda x: len(x[0]), reverse=True)
    
    for old_pkg, new_pkg in sorted_mappings:
        old_path_suffix = old_pkg.replace('.', os.sep)
        new_path_suffix = new_pkg.replace('.', os.sep)
        
        for dirpath, dirnames, _ in os.walk(root_dir, topdown=False):
            if "build" in dirpath: continue
            
            if dirpath.endswith(old_path_suffix):
                base_path = dirpath[: -len(old_path_suffix)]
                new_full_path = os.path.join(base_path, new_path_suffix)
                
                # 避免原地移动
                if os.path.abspath(dirpath) == os.path.abspath(new_full_path):
                    continue

                print(f"    [移动] {old_pkg} \n          From: {dirpath} \n          To:   {new_full_path}")
                
                if os.path.exists(new_full_path):
                    # 合并
                    for item in os.listdir(dirpath):
                        src = os.path.join(dirpath, item)
                        dst = os.path.join(new_full_path, item)
                        if os.path.exists(dst):
                            if os.path.isfile(dst): os.remove(dst)
                            else: continue
                        shutil.move(src, dst)
                    try: shutil.rmtree(dirpath)
                    except: pass
                else:
                    os.makedirs(os.path.dirname(new_full_path), exist_ok=True)
                    shutil.move(dirpath, new_full_path)

    # 清理空目录
    print("[*] 清理残留空目录...")
    for dirpath, dirnames, filenames in os.walk(root_dir, topdown=False):
        if not dirnames and not filenames:
            try:
                # 简单粗暴清理，只清理 org/lsposed 这种
                if "org" in dirpath and "lsposed" in dirpath:
                    os.rmdir(dirpath)
            except: pass

if __name__ == "__main__":
    print("=== 多包名映射替换工具 ===")
    print("当前映射配置:")
    for k, v in PACKAGE_MAPPINGS.items():
        print(f"  {k}  -->  {v}")
    print("-------------------------")
    
    if input("确认开始? (请确保您是在 干净/还原 的源码上运行) y/n: ").lower() == 'y':
        process_files(TARGET_DIR)
        move_directories(TARGET_DIR)
        print("\n完成！请 Clean Project 后重新构建。")
