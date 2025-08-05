// 1.js
Java.perform(function () {
    console.log("[*] Java.perform 开始");

    let Cryptor;
    try {
        Cryptor = Java.use("csii.com.qny.core.network.util.Cryptor");
        console.log("[+] 找到 Cryptor 类");
    } catch (e) {
        console.error("[-] 类未找到:", e.message);
        return;
    }
    


    // ✅ 3. 导出 RPC：调用 encrypt 获取真实密文
    rpc.exports.callDoEncrypt = function (plaintext) {
        return new Promise((resolve, reject) => {
            Java.perform(() => {
                try {
                    console.log(`[RPC] 开始加密: ${plaintext}`);
                    // ✅ 直接调用底层 encrypt 方法（未被 Hook！）
                    let result = Cryptor.encrypt("test111"+plaintext);
                    console.log(`[RPC] 加密成功: ${result}`);
                    resolve(result);
                } catch (error) {
                    console.error("[RPC] 加密失败:", error);
                    reject(error.message);
                }
            });
        });
    };
    rpc.exports.callDoDecrypt = function (plaintext) {
        return new Promise((resolve, reject) => {
            Java.perform(() => {
                try {
                    console.log(`[RPC] 开始解密: ${plaintext}`);
                    // ✅ 直接调用底层 encrypt 方法（未被 Hook！）
                    let result = Cryptor.decrypt(plaintext);
                    resolve(result);
                } catch (error) {
                    reject(error.message);
                }
            });
        });
    };

    console.log("[*] 脚本加载完成，RPC 可用");
});