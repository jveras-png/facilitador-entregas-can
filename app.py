import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# Configuração inicial da página
st.set_page_config(
    page_title="Facilitador de Entregas & Diagnóstico CAN",
    page_icon="🚚",
    layout="wide"
)

# Inicialização de estado (Session State) para persistir dados durante a demonstração
if "logs_offline" not in st.session_state:
    st.session_state.logs_offline = []

if "agenda_manutencao" not in st.session_state:
    st.session_state.agenda_manutencao = [
        {"Placa": "ABC-1D23", "Modelo": "Volvo FH 540", "Data": "2026-12-05", "Componente": "Freios ABS", "Status": "Agendado"},
        {"Placa": "XYZ-9K88", "Modelo": "Mercedes Actros", "Data": "2026-12-07", "Componente": "Troca de Óleo", "Status": "Agendado"},
    ]

# --- BARRA LATERAL: CONTEXTO DO VEÍCULO ---
st.sidebar.title("🚚 Painel do Veículo")
st.sidebar.markdown("**Discente:** João Veras Eloy")
st.sidebar.divider()

veiculo_selecionado = st.sidebar.selectbox(
    "Selecione a Viatura Ativa:",
    ["QWE-4R56 — Scania R450 (SAE J1939)", "RTY-7U89 — Fiat Ducato (OBD-II)"]
)
protocolo = "SAE J1939" if "J1939" in veiculo_selecionado else "OBD-II"
placa_atual = veiculo_selecionado.split(" — ")[0]

st.sidebar.info(f"**Protocolo Ativo:** {protocolo}\n\n**Status ECU:** Conectado via CAN")

modo_offline = st.sidebar.toggle("Simular Área Sem Sinal 4G/5G (Modo Offline)", value=False)
if modo_offline:
    st.sidebar.warning("⚠️ Sem internet. Ativando Edge Storage local.")
else:
    if len(st.session_state.logs_offline) > 0:
        st.sidebar.success(f"🔄 {len(st.session_state.logs_offline)} pacote(s) sincronizado(s) com a nuvem!")
        st.session_state.logs_offline.clear()

# --- CABEÇALHO PRINCIPAL ---
st.title("Facilitador de Entregas e Diagnóstico CAN")
st.caption("Protótipo Executável — Engenharia de Software (UFRN)")

aba1, aba2 = st.tabs([
    "🔧 UC01: Diagnóstico CAN & Saúde (%)",
    "🗺️ UC02: Melhor Rota & Escalonamento de Frota"
])

# ==============================================================================
# CASO DE USO 1: DIAGNOSTICAR FALHAS MECÂNICAS EM TEMPO REAL
# ==============================================================================
with aba1:
    st.subheader(f"Monitoramento Simplificado — {veiculo_selecionado}")
    st.write("Simule os parâmetros enviados pela ECU via barramento CAN para validar as regras de negócio (**RN01, RN02 e RN03**).")

    col_sim1, col_sim2, col_sim3 = st.columns(3)
    with col_sim1:
        temp_motor = st.slider("Temperatura do Motor (°C)", 70, 125, 88)
    with col_sim2:
        pressao_oleo = st.slider("Pressão do Óleo (bar)", 0.5, 5.0, 3.8)
    with col_sim3:
        desgaste_freio = st.slider("Desgaste das Pastilhas/Lonas (%)", 5, 95, 22)

    # Cálculo simplificado de saúde em porcentagem (RN01)
    saude_motor = max(0, min(100, int(100 - max(0, (temp_motor - 90) * 2.5) - max(0, (3.0 - pressao_oleo) * 25))))
    saude_freios = max(0, 100 - desgaste_freio)
    saude_transmissao = 94
    saude_eletrica = 91

    st.markdown("### Indicadores de Saúde dos Componentes")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Motor", f"{saude_motor}%", delta="-Crítico" if saude_motor < 60 else "Normal", delta_color="normal" if saude_motor >= 60 else "inverse")
    m2.metric("Sistema de Freios", f"{saude_freios}%", delta="-Atenção" if saude_freios < 40 else "Normal", delta_color="normal" if saude_freios >= 40 else "inverse")
    m3.metric("Transmissão", f"{saude_transmissao}%", "Estável")
    m4.metric("Sistema Elétrico", f"{saude_eletrica}%", "Estável")

    st.divider()

    # Verificação de Falhas Críticas (RN02)
    alertas = []
    if temp_motor >= 108:
        alertas.append(f"SUPER-AQUECIMENTO DO MOTOR ({temp_motor}°C) — Código {'SPN 110 / FMI 0' if protocolo == 'SAE J1939' else 'P0217'}")
    if pressao_oleo <= 1.5:
        alertas.append(f"BAIXA PRESSÃO DO ÓLEO ({pressao_oleo} bar) — Código {'SPN 100 / FMI 1' if protocolo == 'SAE J1939' else 'P0524'}")
    if saude_freios <= 25:
        alertas.append(f"DESGASTE CRÍTICO NOS FREIOS ({saude_freios}% restante) — Risco de segurança")

    if alertas:
        for alerta in alertas:
            st.error(f"🚨 **ALERTA CRÍTICO (RN02):** {alerta}. Recomenda-se parada segura imediata!")
    else:
        st.success("✅ **Status Operacional:** Nenhuma falha crítica detectada na rede CAN. Veículo apto para viagem.")

    # Botão para registrar telemetria (testando RN03 - Edge Storage)
    if st.button("Registrar Pacote de Telemetria"):
        registro = {
            "Data/Hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "Placa": placa_atual,
            "Protocolo": protocolo,
            "Saúde Motor": f"{saude_motor}%",
            "Saúde Freios": f"{saude_freios}%",
            "Status": "Crítico" if alertas else "Normal"
        }
        if modo_offline:
            st.session_state.logs_offline.append(registro)
            st.warning("💾 **RN03 (Edge Storage):** Sem conexão com a internet. Diagnóstico salvo localmente no dispositivo.")
        else:
            st.info("☁️ Diagnóstico transmitido em tempo real para o painel do Gestor de Frota.")

    if st.session_state.logs_offline:
        st.markdown("#### Fila Local Aguardando Sincronização (Edge Storage)")
        st.dataframe(pd.DataFrame(st.session_state.logs_offline), use_container_width=True)

# ==============================================================================
# CASO DE USO 2: CALCULAR MELHOR ROTA E ESCALONAR MANUTENÇÃO
# ==============================================================================
with aba2:
    st.subheader("Roteirização de Entregas e Previsão de Revisão Preventiva")
    st.write("Calcula a rota mais eficiente e aplica a regra de **Não-Simultaneidade (RN05)** para evitar múltiplos veículos parados.")

    col_rota1, col_rota2 = st.columns([1, 1])

    with col_rota1:
        st.markdown("#### 1. Parâmetros do Frete")
        origem = st.text_input("Centro de Distribuição (Origem)", "CD Natal - Distrito Industrial")
        destinos_disponiveis = [
            "Parnamirim - Centro (18 km)",
            "Macaíba - Zona Logística (26 km)",
            "São Gonçalo do Amarante (22 km)",
            "Ceará-Mirim - Polo Comercial (38 km)",
            "Mossoró - Terminal de Cargas (280 km)"
        ]
        destinos_escolhidos = st.multiselect(
            "Selecione os Pontos de Entrega:",
            destinos_disponiveis,
            default=["Parnamirim - Centro (18 km)", "Macaíba - Zona Logística (26 km)", "São Gonçalo do Amarante (22 km)"]
        )

        data_desejada = st.date_input(
            "Data Prevista para Revisão Pós-Rota:",
            value=datetime(2026, 12, 5).date()
        )

    with col_rota2:
        st.markdown("#### 2. Resultado da Otimização")
        if destinos_escolhidos:
            # Extrai km aproximado e ordena por proximidade (RN04)
            rota_ordenada = sorted(destinos_escolhidos, key=lambda x: int(x.split("(")[1].split(" km")[0]))
            distancia_total = sum(int(x.split("(")[1].split(" km")[0]) for x in rota_ordenada)
            tempo_estimado = int(distancia_total * 1.35)
            desgaste_previsto = round(distancia_total * 0.04, 1)
            saude_pos_rota = max(0, int(saude_freios - desgaste_previsto))

            st.success(f"**Sequência Otimizada (RN04):** {origem} ➔ " + " ➔ ".join(rota_ordenada))

            r1, r2, r3 = st.columns(3)
            r1.metric("Distância Total", f"{distancia_total} km")
            r2.metric("Tempo Estimado", f"{tempo_estimado} min")
            r3.metric("Saúde Freios Pós-Rota", f"{saude_pos_rota}%", delta=f"-{desgaste_previsto}%", delta_color="inverse")

            # Verificação de conflito de agenda na frota (RN05)
            data_str = data_desejada.strftime("%Y-%m-%d")
            conflitos = [item for item in st.session_state.agenda_manutencao if item["Data"] == data_str]

            if saude_pos_rota < 75 or len(conflitos) > 0:
                st.markdown("#### 3. Escalonamento Inteligente de Manutenção (RN05)")
                if conflitos:
                    veiculo_conflito = conflitos[0]["Placa"]
                    nova_data = (data_desejada + timedelta(days=1)).strftime("%Y-%m-%d")
                    st.warning(
                        f"⚠️ **Conflito Detectado (RN05):** A viatura **{veiculo_conflito}** já está agendada para manutenção em **{data_str}**. "
                        f"Para evitar múltiplos veículos parados simultaneamente, o sistema reescalonou automaticamente a revisão para **{nova_data}**."
                    )
                    data_final_agendamento = nova_data
                else:
                    data_final_agendamento = data_str
                    st.info(f"📅 Janela livre na oficina para **{data_final_agendamento}** sem impacto na disponibilidade da frota.")

                if st.button("Confirmar Rota e Agendar Revisão Preventiva"):
                    st.session_state.agenda_manutencao.append({
                        "Placa": placa_atual,
                        "Modelo": veiculo_selecionado.split(" — ")[1],
                        "Data": data_final_agendamento,
                        "Componente": "Revisão Preventiva (Freios/Motor)",
                        "Status": "Confirmado"
                    })
                    st.success(f"✅ Rota iniciada e manutenção escalonada para **{data_final_agendamento}**!")
        else:
            st.info("Selecione ao menos um ponto de entrega para calcular a rota.")

    st.divider()
    st.markdown("#### Cronograma Atual de Manutenção da Frota (Visão do Gestor)")
    st.dataframe(pd.DataFrame(st.session_state.agenda_manutencao), use_container_width=True)
