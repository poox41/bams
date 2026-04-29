/*
 * @Author: Tentel
 * @Date: 2022-05-07 11:02:04
 * @LastEditors: Tentel
 * @LastEditTime: 2022-05-07 14:21:08
 */
window.onload = function () {
    var el = document.getElementById('eye_wrapper');
    var pswInput = document.getElementById('password');
    var eyeSlash = document.getElementById('eye_slash');
    var eye = document.getElementById('eye');
    el.addEventListener('click', function () {
        var type = pswInput.type;
        pswInput.type = type==='password'?'text':'password'
        if(pswInput.type==='text'){
            eyeSlash.classList.remove("is-active");
            eye.classList.add("is-active");
        }else{
            eyeSlash.classList.add("is-active");
            eye.classList.remove("is-active");
        }
    });
}
