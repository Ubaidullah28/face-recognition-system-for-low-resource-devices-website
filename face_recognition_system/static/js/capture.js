let frames = []
let stream = null

function startCamera(){

navigator.mediaDevices.getUserMedia({video:true})

.then(s => {

stream = s

let video = document.getElementById("video")

video.srcObject = s

document.getElementById("capture_status").innerText =
"Camera ready. Position your face."

})

}



function captureFaces(){

let video = document.getElementById("video")

if(video.videoWidth === 0){

alert("Camera not ready")

return

}

frames = []

let canvas = document.createElement("canvas")

let count = 0


let interval = setInterval(()=>{

canvas.width = video.videoWidth
canvas.height = video.videoHeight

let ctx = canvas.getContext("2d")

ctx.drawImage(video,0,0)

let img = canvas.toDataURL("image/jpeg")

frames.push(img)

count++

document.getElementById("capture_status").innerText =
"Capturing faces: "+count+" / 4"


if(count === 4){

clearInterval(interval)

sendFrames()

}

},1200)

}



function getCookie(name) {

let cookieValue = null

if (document.cookie && document.cookie !== '') {

let cookies = document.cookie.split(';')

for (let i = 0; i < cookies.length; i++) {

let cookie = cookies[i].trim()

if (cookie.substring(0, name.length + 1) === (name + '=')) {

cookieValue = decodeURIComponent(cookie.substring(name.length + 1))

break

}

}

}

return cookieValue

}


const csrftoken = getCookie('csrftoken')


function sendFrames(){

let reg_no = document.getElementById("reg_no").value
let name = document.querySelector("[name=name]").value
let role = document.querySelector("[name=role]").value


if(!reg_no || !name){

alert("Please fill Reg No and Name first")

return

}


fetch("/api/register/",{

method:"POST",

headers:{
"Content-Type":"application/json",
"X-CSRFToken":csrftoken
},

body:JSON.stringify({

reg_no:reg_no,
name:name,
role:role,
images:frames

})

})

.then(r => {

if(!r.ok){

throw new Error("Server error")

}

return r.json()

})

.then(data=>{

document.getElementById("capture_status").innerText =
data.message

if(data.status === "success"){

alert(data.message)

}

else{

alert(data.message)

}

})

.catch(error => {

alert("Registration failed. Check server.")

document.getElementById("capture_status").innerText =
"Registration failed."

})

}