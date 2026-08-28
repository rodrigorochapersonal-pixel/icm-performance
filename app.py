import json
from datetime import datetime

import plotly.graph_objects as go
import streamlit as st
from google.oauth2.service_account import Credentials
import gspread

# =========================================================================
# CONEXÃO COM O BANCO DE DADOS (GOOGLE SHEETS)
# =========================================================================
def conectar_google_sheets():
    """Autentica via Service Account e retorna a primeira aba da planilha ICM_Database."""
    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds_dict = st.secrets["gcp_service_account"]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scope)
    client = gspread.authorize(creds)
    return client.open("ICM_Database").sheet1


# =========================================================================
# CONFIGURAÇÃO DA PÁGINA E IDENTIDADE VISUAL
# =========================================================================
st.set_page_config(
    page_title="ICM - Sistema Integrado de Avaliação Física",
    page_icon="🛡️",
    layout="wide",
)

AZUL_ESCURO = "#1e3a8a"
CINZA = "#4b5563"

st.markdown(
    f"""
    <style>
    .stApp {{ background-color: #f4f5f7; }}

    h1, h2, h3 {{ color: {AZUL_ESCURO}; font-family: 'Segoe UI', sans-serif; }}

    section[data-testid="stSidebar"] {{
        background-color: {AZUL_ESCURO};
    }}
    section[data-testid="stSidebar"] * {{
        color: #ffffff !important;
    }}
    section[data-testid="stSidebar"] input, section[data-testid="stSidebar"] select {{
        color: #1f2937 !important;
    }}

    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: #eef0f4;
        border-radius: 8px 8px 0 0;
        padding: 10px 18px;
        color: {CINZA};
        font-weight: 600;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: {AZUL_ESCURO} !important;
        color: #ffffff !important;
    }}

    div[data-testid="stMetric"] {{
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-left: 5px solid {AZUL_ESCURO};
        padding: 16px;
        border-radius: 10px;
        box-shadow: 2px 2px 8px rgba(0,0,0,0.06);
    }}

    div[data-testid="stExpander"] {{
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        box-shadow: 1px 1px 6px rgba(0,0,0,0.05);
    }}

    .stButton > button {{
        background-color: {AZUL_ESCURO};
        color: #ffffff;
        font-weight: 700;
        border-radius: 8px;
        padding: 0.6em 1.2em;
        border: none;
    }}
    .stButton > button:hover {{
        background-color: #16296b;
        color: #ffffff;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛡️ Instituto Corpo em Movimento")
st.subheader("Sistema Integrado de Avaliação Física")
st.divider()

# =========================================================================
# BARRA LATERAL: IDENTIFICAÇÃO DO ALUNO
# =========================================================================
with st.sidebar:
    st.markdown("## 🏋️ ICM Performance")
    st.caption("Instituto Corpo em Movimento")
    st.divider()

    st.header("📋 Identificação")
    professor = st.selectbox("Professor Responsável", ["Rodrigo Rocha", "Ricardo", "Outro"])
    aluno = st.text_input("Nome Completo do Aluno *")
    data_aval = st.date_input("Data da Avaliação", datetime.now())
    peso = st.number_input("Peso Corporal (kg)", min_value=0.0, value=80.0, step=0.5)
    idade = st.number_input("Idade (anos)", min_value=0, value=25, step=1)

    if not aluno:
        st.warning("Nome do aluno é obrigatório.")

# =========================================================================
# ABAS PRINCIPAIS
# =========================================================================
tab_anamnese, tab_performance, tab_funcional = st.tabs(
    ["📋 Anamnese e Triagem", "🏃 Performance Fisiológica e Potência", "💪 Avaliação Funcional e Biomecânica"]
)

# -------------------------------------------------------------------------
# ABA 1: ANAMNESE E TRIAGEM
# -------------------------------------------------------------------------
with tab_anamnese:
    st.markdown("### Objetivo Principal")
    objetivo = st.selectbox(
        "Selecione o objetivo do aluno",
        [
            "Performance LPO",
            "Hipertrofia",
            "Emagrecimento",
            "Reabilitação / Correção Biomecânica",
            "Saúde",
        ],
    )

    st.markdown("### Histórico Clínico")
    col1, col2 = st.columns(2)
    with col1:
        lesoes = st.text_area("Histórico de Lesões/Dores", height=120)
        cirurgias = st.text_area("Cirurgias Prévias", height=120)
    with col2:
        medicamentos = st.text_area("Uso de Medicamentos", height=120)
        historico_cardiaco = st.selectbox("Histórico cardíaco familiar", ["Não", "Sim"])

    st.markdown("### Nível de Atividade Atual")
    nivel_atividade = st.select_slider(
        "Nível de atividade atual",
        options=["Sedentário", "Leve", "Moderado", "Ativo", "Atleta"],
        value="Moderado",
    )

# -------------------------------------------------------------------------
# ABA 2: PERFORMANCE FISIOLÓGICA E POTÊNCIA
# -------------------------------------------------------------------------
with tab_performance:
    st.markdown("### 🫀 Protocolo de Bruce (VO₂ Máx)")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            bruce_min = st.number_input("Minutos cumpridos na esteira", min_value=0, max_value=30, value=0, key="bruce_min")
            bruce_seg = st.number_input("Segundos cumpridos na esteira", min_value=0, max_value=59, value=0, key="bruce_seg")

        tempo_total = bruce_min + (bruce_seg / 60)

        # Fórmula oficial de Bruce (homens/geral)
        vo2_max = (
            14.8 - (1.379 * tempo_total) + (0.451 * tempo_total ** 2) - (0.012 * tempo_total ** 3)
            if tempo_total > 0
            else 0.0
        )
        vo2_max = max(0.0, vo2_max)

        fc_max = 220 - idade
        limiar_l1 = 0.70 * fc_max
        limiar_l2 = 0.90 * fc_max

        with c2:
            st.metric("Tempo Total no Teste", f"{tempo_total:.2f} min")
            st.metric("VO₂ Máx Estimado", f"{vo2_max:.2f} ml/kg/min")

        st.markdown("#### Zonas Cardíacas Alvo")
        z1, z2, z3 = st.columns(3)
        z1.metric("FC Máxima (220 - idade)", f"{fc_max:.0f} bpm")
        z2.metric("Limiar L1 (70% FC Máx)", f"{limiar_l1:.0f} bpm")
        z3.metric("Limiar L2 (90% FC Máx)", f"{limiar_l2:.0f} bpm")

    st.markdown("### 🚀 My Jump — Potência de Pico Neuromuscular")
    with st.container(border=True):
        salto_altura = st.number_input("Altura do Salto Vertical (cm)", min_value=0.0, max_value=100.0, value=0.0, step=0.5)

        # Fórmula de Sayers (Peak Power)
        potencia_sayers = (
            (60.7 * salto_altura) + (45.3 * peso) - 2055
            if salto_altura > 0
            else 0.0
        )
        potencia_sayers = max(0.0, potencia_sayers)

        st.metric("Potência de Pico (Sayers)", f"{potencia_sayers:.0f} W")
        st.caption("P (W) = (60.7 × altura do salto [cm]) + (45.3 × massa corporal [kg]) − 2055")

# -------------------------------------------------------------------------
# ABA 3: AVALIAÇÃO FUNCIONAL E BIOMECÂNICA
# -------------------------------------------------------------------------
with tab_funcional:
    st.markdown("### Checklist de Movimento — 5 Exercícios Essenciais")
    st.caption("Nota base: 3 pontos. Cada falha marcada subtrai 1 ponto da sugestão de nota (mínimo 0).")

    checklists = {
        "1. OVERHEAD SQUAT (OHS)": [
            "Tronco inclinado",
            "Calcanhar subiu",
            "Braços à frente",
            "Valgo dinâmico",
        ],
        "2. GOOD MORNING": [
            "Flexão lombar",
            "Joelho dominante",
            "Perda cervical",
            "Amplitude reduzida",
        ],
        "3. LUNGE IN LINE": [
            "Valgo dinâmico",
            "Oscilação de tronco",
            "Perda de equilíbrio",
            "Não tocou o joelho",
        ],
        "4. FLEXÃO DE BRAÇO": [
            "Seringada (lombar caiu)",
            "Escápula alada",
            "Cabeça caiu (perda cervical)",
            "Quadril subiu primeiro",
        ],
        "5. EQ. UNIPODAL": [
            "Queda de quadril (Trendelenburg)",
            "Oscilação excessiva tornozelo",
            "Uso dos braços p/ equilíbrio",
            "Tempo inferior a 30s",
        ],
    }

    scores = {}
    falhas_marcadas = {}
    videos_enviados = {}

    for exercicio, criterios in checklists.items():
        with st.expander(f"{exercicio}  —  Nota 0 a 3", expanded=False):
            marcadas = []
            for criterio in criterios:
                checked = st.checkbox(criterio, key=f"chk_{exercicio}_{criterio}")
                if checked:
                    marcadas.append(criterio)

            sugestao = max(0, 3 - len(marcadas))
            nota_final = st.slider(
                f"Nota final — {exercicio}",
                min_value=0,
                max_value=3,
                value=sugestao,
                key=f"sl_{exercicio}",
            )

            video = st.file_uploader(
                f"📹 Upload de vídeo — {exercicio}",
                type=["mp4", "mov"],
                key=f"vid_{exercicio}",
            )

            scores[exercicio] = nota_final
            falhas_marcadas[exercicio] = marcadas
            videos_enviados[exercicio] = video.name if video is not None else None

    total_funcional = sum(scores.values())

    st.divider()
    col_score, col_status = st.columns([1, 2])
    with col_score:
        st.metric("Score Funcional Total", f"{total_funcional} / 15")
    with col_status:
        if total_funcional >= 13:
            st.success("Classificação: **Excelente** (≥ 13 pontos)")
        elif total_funcional >= 9:
            st.warning("Classificação: **Moderado** (9 a 12 pontos)")
        else:
            st.error("Classificação: **Crítico** (< 9 pontos)")

    st.markdown("### 🕸️ Mapa de Movimento (Radar)")
    categorias = list(scores.keys())
    valores = list(scores.values())
    # fecha o polígono do radar repetindo o primeiro ponto
    categorias_fechado = categorias + [categorias[0]]
    valores_fechado = valores + [valores[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=valores_fechado,
            theta=categorias_fechado,
            fill="toself",
            name="Score por Exercício",
            line_color=AZUL_ESCURO,
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 3])),
        showlegend=False,
        margin=dict(l=40, r=40, t=30, b=30),
    )
    st.plotly_chart(fig, use_container_width=True)

# =========================================================================
# SALVAMENTO NO GOOGLE SHEETS
# =========================================================================
st.divider()
if st.button("💾 FINALIZAR E SALVAR AVALIAÇÃO COMPLETA"):
    if not aluno:
        st.error("Insira o nome completo do aluno antes de salvar!")
    else:
        try:
            sheet = conectar_google_sheets()
            dados = [
                data_aval.strftime("%d/%m/%Y"),
                professor,
                aluno,
                peso,
                idade,
                objetivo,
                lesoes,
                cirurgias,
                medicamentos,
                historico_cardiaco,
                nivel_atividade,
                round(vo2_max, 2),
                round(fc_max, 0),
                round(limiar_l1, 0),
                round(limiar_l2, 0),
                salto_altura,
                round(potencia_sayers, 0),
                total_funcional,
                json.dumps(scores, ensure_ascii=False),
                json.dumps(falhas_marcadas, ensure_ascii=False),
                json.dumps(videos_enviados, ensure_ascii=False),
            ]
            sheet.append_row(dados)
            st.success(f"Avaliação de {aluno} salva com sucesso na base ICM_Database!")
            st.balloons()
        except Exception as e:
            st.error(f"Erro ao conectar/salvar no Google Sheets: {e}")
            st.info("Dica: verifique se as credenciais em st.secrets['gcp_service_account'] estão corretas e se a planilha ICM_Database foi compartilhada com o e-mail da Service Account.")
