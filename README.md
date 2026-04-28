# AIPracticeMultiModal

Pipeline de extraccion financiera con LLMs para documentos no estructurados.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecutar extraccion

```bash
python extract.py --input data/samples/invoice_01.txt
python extract.py --input data/samples/statement_01.txt
```

Notas:
- Si defines `OPENAI_API_KEY`, se usa extraccion estructurada con LLM.
- Sin API key, usa fallback deterministico (regex + normalizacion + validaciones).

## Evaluacion rapida

```bash
python evaluate.py
```

Evalua 10 documentos de muestra y reporta accuracy por campo y mismatches.

## Archivos clave
- `extract.py`: CLI de extraccion.
- `src/pipeline.py`: orquestacion parser/OCR/LLM/reglas.
- `src/models.py`: schema Pydantic de salida.
- `evaluate.py`: medicion por campo.
- `INTERVIEW_DEMO.md`: guion de demo de 5-7 minutos.
