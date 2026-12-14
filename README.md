# Setter · skill de Claude Code

La ley de los 60 segundos: el negocio que cierra más no es el que tiene mejor oferta, es el que responde a cada lead
en menos de un minuto. Esta skill mide cuánto tardas hoy en responder y te deja montado el setter que lo arregla.

Hecha por [Denis Corral · Setty](https://setty.es).

## Qué hace

1. **Mide** tu tiempo de respuesta real con tus chats de WhatsApp exportados o un CSV de tu CRM: mediana, % respondido en
   menos de 60 s, % que se queda sin respuesta.
2. **Saca tu voz** de tus propios chats (cómo saludas, tus frases, cómo respondes al precio) para que el setter escriba
   como tú y no como un bot.
3. **Te hace 5 preguntas** sobre tu oferta, por dónde te entran los leads, cómo cualificas, tu tono y tus casos reales.
4. **Escribe el kit del setter**: prompt listo para pegar en tu agente (n8n, ManyChat, GPT…), primer mensaje por canal,
   cualificación, objeciones, seguimientos (a la media hora, a las 2 h, al día siguiente…) y paso a llamada o a humano.
5. **Lo prueba** con 3 conversaciones simuladas (lead caliente, lead que duda por el precio, lead que no encaja) y corrige
   el prompt hasta que salen limpias.

## Qué necesitas

- [Claude Code](https://claude.com/claude-code)
- Python 3 (solo librería estándar)

## Instalación

```bash
git clone https://github.com/deniscorral3am/setter-skill.git ~/.claude/skills/setter
```

## Uso

En Claude Code escribe `/setter` (o «monta mi setter»). Si quieres el «antes», ten a mano tus chats exportados
(WhatsApp → chat → Exportar chat → Sin archivos) o el CSV de leads.

Medir a mano, sin Claude:

```bash
python3 ~/.claude/skills/setter/motor/medir.py ~/Downloads/chats --yo "Tu nombre"
python3 ~/.claude/skills/setter/motor/medir.py leads.csv --entrada created_at --respuesta first_reply_at
```

Los kits se guardan en `~/Desktop/Setter/<negocio>/`.

## Estructura

- `SKILL.md`: instrucciones de la skill
- `motor/medir.py`: tiempo de respuesta desde WhatsApp o CSV
- `ref/kit.md`: plantilla del kit
- `ref/reglas.md`: reglas de un buen setter

¿Quieres que te responda un setter en menos de 60 segundos sin contratar a nadie? Eso es [Setty](https://setty.es).
