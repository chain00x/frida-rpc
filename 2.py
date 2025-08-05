# mitmproxy_script.py
from mitmproxy import http
from urllib.parse import parse_qs, urlencode, unquote
import encrypt
import json

# 缓存：记录哪些 URL 需要处理

def request(flow: http.HTTPFlow):

    if('_encstr_' in flow.request.get_text()):
        # 解析表单数据
        form_data = parse_qs(flow.request.get_text(), keep_blank_values=True)
        print(f"原始 form: {form_data}")

        if "_encstr_" not in form_data:
            return

        # 获取 _encstr_ 并 URL 解码
        encstr_encoded = form_data["_encstr_"][0]
        encstr_decoded = unquote(encstr_encoded)
        print(f"解码后 _encstr_: {type(encstr_decoded)}")

        # 假设 encstr_decoded 是 JSON 字符串（明文）
        try:
            encrypted = encrypt.encrypt(encstr_decoded)
            if not encrypted:
                return

            # 更新 form_data
            form_data["_encstr_"] = [encrypted]
            print(f"✅ 加密后 _encstr_: {form_data}")

            # 重新编码 body
            new_body = urlencode(form_data, doseq=True)
            flow.request.content = new_body.encode("utf-8")

            # 更新 Content-Length
            flow.request.headers["Content-Length"] = str(len(new_body))

            print("[*] 请求已重加密，继续发送")

        except Exception as e:
            print(f"[-] 处理失败: {e}")
def response(flow: http.HTTPFlow):
    raw_body = flow.response.get_text()
    content_type = flow.response.headers.get("Content-Type", "")
    is_json = "json" in content_type.lower()
    if is_json:
        data = json.loads(raw_body)
        if('_encstr_' in data):
            ciphertext = data['_encstr_']
            print(ciphertext)
            print(encrypt.decrypt(str(ciphertext)))
            plaintext = encrypt.decrypt(ciphertext)
            # print(plaintext)
            data['_encstr_'] = plaintext
            flow.response.text = json.dumps(data)