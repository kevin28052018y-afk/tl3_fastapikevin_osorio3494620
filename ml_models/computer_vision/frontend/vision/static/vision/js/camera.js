
const video = document.getElementById("camera");
const canvas = document.getElementById("overlay");
const context = canvas.getContext("2d");

const iniciar = document.getElementById("iniciar");
const detener = document.getElementById("detener");

const placeholder = document.getElementById("placeholder");
const estado = document.getElementById("estado-camara");
const contador = document.getElementById("contador");

const csrfForm = document.getElementById("csrf-form");

let stream = null;
let ejecutando = false;
let procesando = false;


// Mostrar estado
function cambiarEstado(mensaje, color) {
    estado.textContent = mensaje;
    estado.style.color = color;
}


// Iniciar cámara
iniciar.addEventListener("click", async () => {

    try {

        cambiarEstado("Solicitando acceso...", "#fbbf24");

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

        placeholder.style.display = "none";

        cambiarEstado("Cámara activa", "#22c55e");

        iniciar.disabled = true;
        detener.disabled = false;

        ejecutando = true;

        procesarFotogramas();

    } catch (error) {

        console.error("Error al iniciar cámara:", error);

        cambiarEstado(error.message, "#ef4444");

        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
        }

    }

});


// Capturar y enviar imágenes
async function procesarFotogramas() {

    if (!ejecutando || procesando) return;

    if (video.readyState >= 2) {

        procesando = true;

        try {

            const captura = document.createElement("canvas");

            captura.width = video.videoWidth;
            captura.height = video.videoHeight;

            const capturaContext = captura.getContext("2d");

            capturaContext.drawImage(
                video,
                0,
                0,
                captura.width,
                captura.height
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
            console.log("RESPUESTA DEL SERVIDOR:", resultado);

            console.log("Respuesta de Django:", resultado);

            if (!respuesta.ok) {
                throw new Error(resultado.error || "Error del servidor.");
            }

            if (ejecutando) {
                dibujarRostros(resultado);
            }

        } catch (error) {

            console.error("Error de detección:", error);

            cambiarEstado("Error: " + error.message, "#ef4444");

        } finally {

            procesando = false;

        }

    }

    if (ejecutando) {
        setTimeout(procesarFotogramas, 300);
    }

}


// Dibujar rectángulos
function dibujarRostros(resultado) {

    context.clearRect(0, 0, canvas.width, canvas.height);

    const rostros = resultado.rostros || [];

    rostros.forEach(rostro => {

        context.strokeStyle = "#22c55e";
        context.lineWidth = 3;

        context.strokeRect(
            rostro.x,
            rostro.y,
            rostro.width,
            rostro.height
        );

        context.fillStyle = "#22c55e";
        context.font = "16px Arial";

        context.fillText(
            "Rostro detectado",
            rostro.x,
            Math.max(rostro.y - 10, 20)
        );

    });

    contador.textContent = resultado.total;

    cambiarEstado(
        resultado.total > 0
            ? "Rostro detectado"
            : "Buscando rostros...",
        resultado.total > 0 ? "#22c55e" : "#fbbf24"
    );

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

    placeholder.style.display = "flex";

    contador.textContent = "0";

    cambiarEstado("Cámara desactivada", "#fbbf24");

    iniciar.disabled = false;
    detener.disabled = true;

}
