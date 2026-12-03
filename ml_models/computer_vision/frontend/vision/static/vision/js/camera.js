const video = document.getElementById("camera");
const canvas = document.getElementById("overlay");
const context = canvas.getContext("2d");
const caja = document.getElementById("camera-box");

const iniciar = document.getElementById("iniciar");
const detener = document.getElementById("detener");

const placeholder = document.getElementById("placeholder");
const estado = document.getElementById("estado-camara");
const contador = document.getElementById("contador");

const csrfForm = document.getElementById("csrf-form");

let stream = null;
let ejecutando = false;
let procesando = false;


// Muestra el estado actual. tipo: "ok", "warn", "error" o "" (neutro)
function cambiarEstado(mensaje, tipo = "") {
    estado.textContent = mensaje;
    estado.className = tipo ? "estado " + tipo : "estado";
}


// Iniciar cámara
iniciar.addEventListener("click", async () => {

    try {

        cambiarEstado("Solicitando acceso a la cámara...", "warn");

        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            throw new Error("El navegador no permite acceder a la cámara.");
        }

        stream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: { ideal: 640 },
                height: { ideal: 480 },
                facingMode: "user"
            },
            audio: false
        });

        video.srcObject = stream;

        await new Promise(resolve => {
            video.onloadedmetadata = resolve;
        });

        await video.play();

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        // La caja toma la proporción real de la cámara para que
        // los recuadros coincidan con el video.
        caja.style.aspectRatio = video.videoWidth + " / " + video.videoHeight;

        placeholder.style.display = "none";

        cambiarEstado("Cámara activa", "ok");

        iniciar.disabled = true;
        detener.disabled = false;

        ejecutando = true;

        procesarFotogramas();

    } catch (error) {

        console.error("Error al iniciar cámara:", error);

        cambiarEstado(error.message, "error");

        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
        }

    }

});


// Capturar y enviar imágenes al servidor
async function procesarFotogramas() {

    if (!ejecutando || procesando) return;

    if (video.readyState >= 2) {

        procesando = true;

        try {

            const captura = document.createElement("canvas");

            captura.width = video.videoWidth;
            captura.height = video.videoHeight;

            captura.getContext("2d").drawImage(
                video, 0, 0, captura.width, captura.height
            );

            const blob = await new Promise(resolve => {
                captura.toBlob(resolve, "image/jpeg", 0.85);
            });

            if (!blob) {
                throw new Error("No se pudo capturar la imagen.");
            }

            const datos = new FormData();

            datos.append("frame", blob, "frame.jpg");

            const csrfToken = csrfForm.querySelector(
                '[name="csrfmiddlewaretoken"]'
            ).value;

            datos.append("csrfmiddlewaretoken", csrfToken);

            const respuesta = await fetch(csrfForm.dataset.url, {
                method: "POST",
                body: datos
            });

            const resultado = await respuesta.json();

            if (!respuesta.ok) {
                throw new Error(resultado.error || "Error del servidor.");
            }

            if (ejecutando) {
                dibujarRostros(resultado);
            }

        } catch (error) {

            console.error("Error de detección:", error);

            cambiarEstado("Error: " + error.message, "error");

        } finally {

            procesando = false;

        }

    }

    if (ejecutando) {
        setTimeout(procesarFotogramas, 300);
    }

}


// Dibujar un recuadro por cada rostro
function dibujarRostros(resultado) {

    context.clearRect(0, 0, canvas.width, canvas.height);

    const rostros = resultado.rostros || [];

    context.strokeStyle = "#1a7f37";
    context.lineWidth = 3;

    rostros.forEach(rostro => {
        context.strokeRect(rostro.x, rostro.y, rostro.width, rostro.height);
    });

    contador.textContent = resultado.total;

    if (resultado.total > 0) {
        cambiarEstado("Rostro detectado", "ok");
    } else {
        cambiarEstado("Buscando rostros...", "warn");
    }

}


// Detener cámara
detener.addEventListener("click", detenerCamara);

function detenerCamara() {

    ejecutando = false;

    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }

    video.srcObject = null;

    context.clearRect(0, 0, canvas.width, canvas.height);

    caja.style.aspectRatio = "";

    placeholder.style.display = "flex";

    contador.textContent = "0";

    cambiarEstado("Cámara apagada");

    iniciar.disabled = false;
    detener.disabled = true;

}
