# CLIPMASTER AI — prototipo inicial

Esta es una primera base técnica, no un APK ni una aplicación ya publicada.

## Qué hace esta versión
- Permite subir videos MP4, MOV, MKV o WEBM.
- Genera segmentos verticales MP4 de duración elegida.
- No añade marca de agua.

## Limitaciones importantes
- Los segmentos se distribuyen a lo largo del video; todavía no hay detección inteligente de momentos virales.
- No procesa enlaces de YouTube, Instagram, TikTok, WhatsApp ni transmisiones en vivo.
- Para funcionar desde Android debe desplegarse primero en un servidor con FFmpeg.
- Usa únicamente videos propios o cuyo uso tengas autorizado.

## Despliegue
Requiere Docker y FFmpeg. El archivo render.yaml propone un servicio Render de pago; revisa los costos antes de desplegar.
