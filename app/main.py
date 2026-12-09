import os
from fastapi import FastAPI, HTTPException, Header, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from uuid import uuid4

from app.schemas import (
    LancarNotaDTO,
    NotaResponseDTO,
    BoletimAlunoDTO,
    MensagemErroDTO
)

app = FastAPI(
    title="EduNotas API — Serviço de Consulta Acadêmica",
    description="Web Service RESTful de demonstração para consulta e lançamento de notas.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Em producao estrita, substitua pela URL do front-end
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-API-Key"],
)

# Variavel injetada pela nuvem (Render)
CHAVE_MESTRA = os.getenv("API_KEY_SECRETA", "chave_local_dev_123")

@app.get("/api/v1/health")
def healthcheck():
    return {"status": "ONLINE", "servico": "FastAPI Nuvem IFPA"}

    
# --- Base de Dados Simulada em Memória ---
ALUNOS_DB = {
    "20262BCC0012": "Eliel Santos",
    "20262BCC0045": "Maria Oliveira"
}

NOTAS_DB = {}

# --- ENDPOINTS RESTful ---

@app.post(
    "/api/v1/notas",
    response_model=NotaResponseDTO,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": MensagemErroDTO}, 404: {"model": MensagemErroDTO}},
    summary="Lançar nota de avaliação",
    tags=["Notas"]
)
def lancar_nota(payload: LancarNotaDTO, x_api_key: str = Header(None)):
    """
    Cadastra uma nova nota para o aluno e retorna o registro formatado.
    """
    if payload.matricula_aluno not in ALUNOS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Matrícula '{payload.matricula_aluno}' não encontrada no cadastro acadêmico."
        )

    # Validacao do cabecalho de seguranca
    if not x_api_key or x_api_key != CHAVE_MESTRA:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Acesso Negado: Cabecalho 'X-API-Key' ausente ou invalido."
            )
    
    situacao = "APROVADO_PARCIAL" if payload.nota >= 7.0 else "EM_RECUPERACAO"

    id_registro = f"REG-{uuid4().hex[:6].upper()}"
    novo_registro = {
        "id_registro": id_registro,
        "matricula_aluno": payload.matricula_aluno,
        "disciplina": payload.disciplina,
        "sigla_avaliacao": payload.sigla_avaliacao,
        "nota": payload.nota,
        "situacao": situacao
    }

    NOTAS_DB[id_registro] = novo_registro
    #return novo_registro
    return {
        "status": "SUCESSO",
        "id_gerado": "TX-2026-99",
        "mensagem": f"Nota {payload.nota} em '{payload.disciplina}' ({payload.sigla_avaliacao}) registrada para a matrícula {payload.matricula_aluno} com sucesso!" 
        }


@app.get(
    "/api/v1/alunos/{matricula}/boletim",
    response_model=BoletimAlunoDTO,
    status_code=status.HTTP_200_OK,
    responses={404: {"model": MensagemErroDTO}},
    summary="Consultar boletim do aluno",
    tags=["Consultas Acadêmicas"]
)
def obter_boletim(matricula: str):
    """
    Retorna o histórico de notas e calcula a média parcial do aluno.
    """
    if matricula not in ALUNOS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Aluno com matrícula '{matricula}' não foi encontrado."
        )

    nome_aluno = ALUNOS_DB[matricula]
    notas_aluno = [n for n in NOTAS_DB.values() if n["matricula_aluno"] == matricula]

    media = sum(n["nota"] for n in notas_aluno) / len(notas_aluno) if notas_aluno else 0.0

    return {
        "matricula_aluno": matricula,
        "nome_aluno": nome_aluno,
        "media_parcial": round(media, 2),
        "historico_notas": notas_aluno
    }


@app.delete(
    "/api/v1/notas/{id_registro}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": MensagemErroDTO}},
    summary="Remover lançamento de nota",
    tags=["Notas"]
)
def remover_nota(id_registro: str):
    """
    Remover um registro de nota lançado incorretamente pelo seu ID de registro.
    """
    if id_registro not in NOTAS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registro de nota '{id_registro}' não encontrado."
        )
    del NOTAS_DB[id_registro]
    return None