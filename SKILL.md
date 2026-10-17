---
name: setter
description: Monta un setter que responde a cada lead en menos de 60 segundos (la ley de los 60 segundos de Setty). Mide cuánto tardas hoy en responder (chats de WhatsApp o CSV del CRM), hace 5 preguntas sobre tu oferta y deja el kit del setter hecho (prompt del agente, mensajes de entrada por canal, cualificación, objeciones, seguimientos y paso a llamada) y probado con conversaciones simuladas. Úsala cuando digan /setter, «comenta SETTER», «monta mi setter», «respondo tarde a los leads» o «cuánto tardo en responder».
---

# /setter: la ley de los 60 segundos

Idea: el lead que levanta la mano está caliente unos minutos. Si respondes en horas o días, ya habló con otro o se le
pasó. El negocio que cierra mucho no tiene mejor oferta: contesta **siempre en menos de 60 segundos**, también de noche,
comiendo o en fin de semana. Esta skill mide el hueco y deja montado el setter que lo tapa.

Motor: `~/.claude/skills/setter/motor/` · Kits: `~/Desktop/Setter/<negocio>/` · Plantilla del kit: `ref/kit.md`
· Reglas de buen setting: `ref/reglas.md`.

## 1. Medir (si hay datos; si no, saltar al paso 2)
- Chats de WhatsApp: en cada chat «Exportar chat → Sin archivos» y dejar los `.txt` en una carpeta.
  `python3 motor/medir.py <carpeta> --yo "<nombre con el que sale en el chat>" --json ~/Desktop/Setter/<negocio>/medicion.json`
- CSV del CRM (una fila por lead con fecha de entrada y de primera respuesta):
  `python3 motor/medir.py leads.csv [--entrada <col> --respuesta <col>] --json …/medicion.json`
- Contar el resultado claro: mediana, % respondido en menos de 60 s y % sin responder. Ese es el «antes».
  Nunca inventar cifras: si no hay datos, se dice que no se midió.

## 2. Las 5 preguntas (AskUserQuestion, en dos tandas: 4 + 1; opciones sacadas de lo que ya se sepa)
1. **Qué vendes y a quién**: oferta, precio aproximado, para quién es y para quién NO es.
2. **Por dónde entran los leads**: comentario con palabra clave · respuesta a historia · DM directo · formulario de anuncio
   · WhatsApp desde la web. Puede ser varios.
3. **Qué cuenta como cualificado**: 3–4 preguntas que filtran (situación, objetivo, urgencia, capacidad de inversión) y
   cuál es el siguiente paso (enlace de calendario, llamada en frío, pago directo). Pedir el enlace real.
4. **Tono y quién habla**: en nombre de quién escribe (la marca o la persona), tú/usted, emojis sí/no, frases que dice siempre.
5. **Prueba que se puede usar**: casos, resultados y testimonios reales. **Nunca inventar** cifras, casos ni capturas.
Si dice «tú decides», elegir lo más prudente y apuntarlo en el resumen final.

## 3. Escribir el kit (`~/Desktop/Setter/<negocio>/kit.md`, siguiendo `ref/kit.md` sección por sección)
1. **Prompt del setter** listo para pegar en el agente (n8n, ManyChat, Setty, GPT…): rol, objetivo único, reglas de
   `ref/reglas.md`, cualificación, cuándo mandar el enlace y cuándo pasar a humano.
2. **Primer mensaje por canal** (uno por cada entrada del paso 2): corto, con su nombre, contesta a lo que pidió y acaba
   en pregunta.
3. **Cualificación**: las preguntas en orden, una por mensaje, con qué hacer en cada respuesta (seguir, nutrir, descartar).
4. **Objeciones**: las 5–8 más probables de su oferta → respuesta en 2–3 líneas que vuelve a una pregunta.
5. **Seguimientos** si deja de contestar: a los 15 min, 4 h, 24 h, 3 días y 7 días; cada uno aporta algo nuevo.
6. **Paso a llamada / cierre** y **paso a humano** (enfado, pide hablar con una persona, caso raro, ya es cliente).
7. **Cómo cumplir los 60 s**: quién o qué responde fuera de horario y qué se mide cada semana (repetir el paso 1).
Textos con sus palabras literales. Mensajes de chat: 1–3 líneas, nada de bloques.

## 4. Probar el setter (obligatorio antes de entregar)
Simular 3 conversaciones completas en `~/Desktop/Setter/<negocio>/pruebas.md`, haciendo tú de lead y siguiendo el prompt
al pie de la letra: **(a)** lead caliente que encaja, **(b)** lead que pregunta el precio de entrada y duda, **(c)** lead
que no encaja. Revisar contra `ref/reglas.md`: ¿más de una pregunta por mensaje? ¿suelta el precio o el enlace antes de
cualificar? ¿algún mensaje de más de 3 líneas? ¿descarta con educación? Corregir el prompt y repetir hasta que las tres
salgan limpias.

## 5. Entregar
En la respuesta, corto: el «antes» medido (o «sin medir»), la ruta del kit, qué decisiones se tomaron por defecto y qué
falta que confirme (enlace de calendario, casos reales, horario de humano). Ofrecer montarlo en su canal.

## Trampas
- Responder rápido no es responder cualquier cosa: el primer mensaje contesta a lo que pidió (el recurso, el precio, la
  duda) antes de preguntar nada.
- WhatsApp y Meta cortan los mensajes de empresa fuera de la ventana de 24 h: los seguimientos de 3 y 7 días tienen que ir
  por plantilla aprobada o por el canal donde siga abierta la conversación.
- Un setter que manda el enlace del calendario a todo el mundo llena la agenda de gente que no compra: cualificar primero.
