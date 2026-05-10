import os
import re

# 目标文件路径
TARGET_FILE = "./patch/src/main/java/org/lsposed/patch/NPatch.java"

def fix_npatch_logic():
    # 自动查找文件
    file_path = TARGET_FILE
    if not os.path.exists(file_path):
        for root, dirs, files in os.walk("."):
            if "NPatch.java" in files:
                file_path = os.path.join(root, "NPatch.java")
                break
    
    if not os.path.exists(file_path):
        print("错误: 找不到 NPatch.java")
        return

    print(f"正在修复文件: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 替换目标代码块
    # 原逻辑: try (var is = ...) { dstZFile.add(...) }
    # 新逻辑: var is = ...; if (is != null) { try(is) { dstZFile.add(...) } } else { continue; }
    
    # 我们使用正则来精准替换循环体
    # 匹配 for (String arch : ARCHES) { ... } 结构
    
    pattern = r'(for\s*\(\s*String\s+arch\s*:\s*ARCHES\s*\)\s*\{)([\s\S]+?)(\}\s*logger\.i\("Embedding modules..."\);)'
    
    def replacement(match):
        header = match.group(1)
        body = match.group(2)
        footer = match.group(3)
        
        # 构造新的安全逻辑
        new_body = """
                    String entryName = "assets/npatch/so/" + arch + "/libnpatch.so";
                    InputStream is = getClass().getClassLoader().getResourceAsStream(entryName);
                    if (is == null) {
                        logger.d("Skipping missing arch: " + arch);
                        continue;
                    }
                    try (is) {
                        dstZFile.add(entryName, is, false); // no compress for so
                    } catch (Throwable e) {
                        throw new PatchError("Error when adding native lib: " + entryName, e);
                    }
                    logger.d("added " + entryName);
        """
        return header + new_body + footer

    new_content = re.sub(pattern, replacement, content)

    # 额外检查：如果资源路径被之前的脚本错误修改了，这里强制改回 "assets/npatch/so/"
    # 这一步是为了防止 "com.revised..." 路径导致的找不到文件
    new_content = re.sub(r'"assets/.+?/so/"', '"assets/npatch/so/"', new_content)
    new_content = re.sub(r'"assets/.+?/mtprovider.dex"', '"assets/npatch/mtprovider.dex"', new_content)

    if new_content != content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("修复成功！已添加空指针检查，并修正资源路径。")
    else:
        print("未发现匹配的代码块，可能是文件已被修改过。")

if __name__ == "__main__":
    fix_npatch_logic()
