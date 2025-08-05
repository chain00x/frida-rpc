# encrypt.py - 持久化 Frida 连接版本
import frida
import time
import threading

# 全局变量保存连接状态
_session = None
_script = None
_device = None
_lock = threading.Lock()  # 线程安全
_initialized = False
_package_name = "黔农云"  # ✅ 替换为真实包名！


def _ensure_connection():
    """
    确保已连接并注入脚本（只执行一次）
    """
    global _session, _script, _device, _initialized

    with _lock:
        if _initialized and _script:
            return True

        try:
            # 1. 连接设备
            _device = frida.get_device_manager().add_remote_device("127.0.0.1:12345")
            print("[+] Frida 设备连接成功")

            # 2. 附加进程
            _session = _device.attach(_package_name)
            print(f"[+] 附加到进程: {_package_name}")

            # 3. 读取 JS 脚本
            with open("1.js", "r", encoding="utf-8") as f:
                js_code = f.read()

            # 4. 创建并加载脚本
            _script = _session.create_script(js_code)

            def on_message(msg, data):
                if msg["type"] == "send":
                    print("[Frida]", msg["payload"])
                else:
                    print("[Frida]", msg)

            _script.on("message", on_message)
            _script.load()

            print("[*] 脚本已加载，等待 RPC...")

            # 给脚本一点时间初始化
            time.sleep(0.5)

            _initialized = True
            return True

        except Exception as e:
            print(f"[-] 初始化失败: {e}")
            _cleanup()
            return False


def _cleanup():
    """
    清理资源
    """
    global _script, _session, _initialized
    with _lock:
        if _script:
            try:
                _script.unload()
            except:
                pass
            _script = None
        if _session:
            try:
                _session.detach()
            except:
                pass
            _session = None
        _initialized = False


def encrypt(data):
    """
    加密（复用已有连接）
    """
    if not _ensure_connection():
        print("[-] 无法建立连接，加密失败")
        return None

    try:
        print(f"[encrypt] 正在加密: {data}")
        result = _script.exports.call_do_encrypt(data)
        print(f"[encrypt] 加密结果: {result}")
        return result
    except Exception as e:
        print(f"[-] 加密调用失败: {e}")
        _cleanup()  # 断开重连
        return None


def decrypt(data):
    """
    解密（复用已有连接）
    """
    if not _ensure_connection():
        print("[-] 无法建立连接，解密失败")
        return None

    try:
        print(f"[decrypt] 正在解密: {data}")
        result = _script.exports.call_do_decrypt(data)
        print(f"[decrypt] 解密结果: {result}")
        return result
    except Exception as e:
        print(f"[-] 解密调用失败: {e}")
        _cleanup()  # 断开重连
        return None


# 可选：程序退出时自动清理
import atexit
atexit.register(_cleanup)