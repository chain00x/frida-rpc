
Java.perform(function () {
let PEJniLibbck = Java.use("com.csii.njaesencryption.PEJniLibbck");
PEJniLibbck["telecomSMEncrypt"].implementation = function (str, str2) {
    if(str.indexOf('test111') > -1){
        str = str.replace(/test111/g, "");
        return this.telecomSMEncrypt(str,str2)
    }
    return str;
};

PEJniLibbck["telecomSMDecrypt"].implementation = function (str) {
    if(str.indexOf('{"')>-1){
        return str;
    }
    else{
    return this["telecomSMDecrypt"](str);;
    }
    
};

});