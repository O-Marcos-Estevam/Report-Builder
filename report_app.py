"""
PLATAFORMA DE RELATÓRIOS DIÁRIOS - FUNDOS
Aplicação Streamlit para geração automatizada de relatórios

Autor: Conversão para Streamlit
Data: 28/10/2025
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
import sys
import logging
import threading
import time
from pathlib import Path
import json
import configparser
import tempfile
import io
import subprocess

# Verifica se está sendo executado via streamlit
def is_streamlit_running():
    try:
        # Tenta acessar o session_state para verificar se está no contexto do Streamlit
        _ = st.session_state
        return True
    except:
        return False

# Se não estiver rodando via streamlit, executa automaticamente
if not is_streamlit_running():
    print("🚀 Detectado execução direta do Python")
    print("📱 Iniciando aplicação via Streamlit...")
    print("🔗 URL: http://localhost:8501")
    print("=" * 50)
    
    try:
        # Executa via streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", __file__,
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Aplicação encerrada pelo usuário")
    except Exception as e:
        print(f"❌ Erro ao executar via Streamlit: {e}")
        print("💡 Tente executar manualmente: streamlit run app_report.py")
    
    sys.exit()

# Configuração da página
st.set_page_config(
    page_title="Relatórios Diários - Fundos Bloko",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f4e79 0%, #2e5984 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    
    .main-header h1 {
        color: white;
        text-align: center;
        margin: 0;
        font-size: 2.5rem;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #1f4e79;
    }
    
    .status-success {
        background-color: #d4edda;
        border-color: #c3e6cb;
        color: #155724;
        padding: 0.75rem;
        border-radius: 5px;
        border-left: 4px solid #28a745;
    }
    
    .status-error {
        background-color: #f8d7da;
        border-color: #f5c6cb;
        color: #721c24;
        padding: 0.75rem;
        border-radius: 5px;
        border-left: 4px solid #dc3545;
    }
    
    .status-warning {
        background-color: #fff3cd;
        border-color: #ffeaa7;
        color: #856404;
        padding: 0.75rem;
        border-radius: 5px;
        border-left: 4px solid #ffc107;
    }
    
    .sidebar-section {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    
    .code-block {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

class MockReportGenerator:
    """Classe mock para simular o gerador de relatórios"""
    
    def __init__(self):
        self.config = {}
        self.input_date = None
        self.input_date_str = None
        
    def conectar_access(self):
        """Simula conexão com Access"""
        time.sleep(1)
        return True
        
    def executar_query_principal(self):
        """Simula execução da query principal"""
        time.sleep(2)
        # Retorna dados simulados
        data = {
            'DATA_BASE': [datetime.now().date()] * 5,
            'CARTEIRA': ['FUNDO A', 'FUNDO B', 'FUNDO C', 'FUNDO D', 'FUNDO E'],
            'PL': [1000000, 2000000, 1500000, 800000, 1200000],
            'PL_D1': [990000, 1980000, 1480000, 790000, 1180000],
            'SALDOCAIXAATUAL': [50000, 100000, 75000, 40000, 60000]
        }
        return pd.DataFrame(data)
    
    def processar_fidcs(self):
        """Simula processamento de FIDCs"""
        time.sleep(1.5)
        return True
        
    def processar_qore(self):
        """Simula processamento Qore"""
        time.sleep(1.5)
        return True
        
    def salvar_relatorio_final(self):
        """Simula salvamento do relatório"""
        time.sleep(1)
        return True
        
    def executar(self, config=None):
        """Simula execução completa do relatório"""
        try:
            # Simula as etapas do processo
            self.conectar_access()
            df = self.executar_query_principal()
            self.processar_fidcs()
            self.processar_qore()
            self.salvar_relatorio_final()
            
            return True, df
        except Exception as e:
            return False, str(e)

class StreamlitReportApp:
    """Classe principal da aplicação Streamlit"""
    
    def __init__(self):
        self.setup_session_state()
        self.setup_logging()
        
    def setup_session_state(self):
        """Inicializa variáveis de sessão"""
        # Inicializa APENAS variáveis que NÃO são gerenciadas por widgets
        if 'report_generator' not in st.session_state:
            st.session_state.report_generator = MockReportGenerator()
        
        if 'last_execution' not in st.session_state:
            st.session_state.last_execution = None
            
        if 'execution_log' not in st.session_state:
            st.session_state.execution_log = []
            
        if 'config_loaded' not in st.session_state:
            st.session_state.config_loaded = False
            
        if 'current_data' not in st.session_state:
            st.session_state.current_data = None
            
        if 'processing' not in st.session_state:
            st.session_state.processing = False
            
        if 'selected_date' not in st.session_state:
            st.session_state.selected_date = datetime.now().date()
            
        # Inicializa valores padrão para widgets (serão sobrescritos pelos widgets)
        if 'data_option' not in st.session_state:
            st.session_state.data_option = "Data Atual"
            
        if 'debug_mode' not in st.session_state:
            st.session_state.debug_mode = False
            
        if 'save_backup' not in st.session_state:
            st.session_state.save_backup = True
            
        if 'auto_refresh' not in st.session_state:
            st.session_state.auto_refresh = False
            
        if 'batch_size' not in st.session_state:
            st.session_state.batch_size = 10
            
        if 'db_path' not in st.session_state:
            st.session_state.db_path = r"C:\bloko\Fundos - Documentos\00. Monitoramento\01. Rotinas\03. Arquivos Rotina\09. Base_de_Dados\Base Fundos_V2.accdb"
            
        if 'temp_report_path' not in st.session_state:
            st.session_state.temp_report_path = r"C:\bloko\Fundos - Documentos\00. Monitoramento\01. Rotinas\Report Diário\Teste V3 - Lucas\v3_temp_report.xlsx"
            
        if 'reports_dir' not in st.session_state:
            st.session_state.reports_dir = r"C:\bloko\Fundos - Documentos\00. Monitoramento\01. Rotinas\Report Diário\REPORTS"
    
    def setup_logging(self):
        """Configura logging para Streamlit"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def render_header(self):
        """Renderiza cabeçalho principal"""
        st.markdown("""
        <div class="main-header">
            <h1>📊 Relatórios Diários - Fundos Bloko</h1>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Renderiza sidebar com configurações"""
        st.sidebar.markdown("## ⚙️ Configurações")
        
        # Seção de Data
        st.sidebar.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.sidebar.markdown("### 📅 Data do Relatório")
        
        # Opções de data - widget gerencia automaticamente st.session_state.data_option
        data_option = st.sidebar.radio(
            "Escolha a data:",
            ["Data Atual", "Data Específica", "Carregar do Excel"],
            index=0,  # Define índice padrão
            key="data_option"
        )
        
        # Usa o valor diretamente do session_state (gerenciado pelo widget)
        selected_date = None
        if st.session_state.data_option == "Data Atual":
            selected_date = datetime.now().date()
            st.sidebar.success(f"Data selecionada: {selected_date.strftime('%d/%m/%Y')}")
            
        elif st.session_state.data_option == "Data Específica":
            selected_date = st.sidebar.date_input(
                "Selecione a data:",
                value=datetime.now().date(),
                key="custom_date"
            )
            
        elif st.session_state.data_option == "Carregar do Excel":
            st.sidebar.info("A data será carregada da célula A2 do Excel")
            selected_date = None
        
        # Armazena em variável separada (não conflita com widgets)
        st.session_state.selected_date = selected_date
        st.sidebar.markdown('</div>', unsafe_allow_html=True)
        
        # Seção de Configuração de Caminhos
        st.sidebar.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.sidebar.markdown("### 📁 Configuração de Arquivos")
        
        # Campos para configurar caminhos - widgets gerenciam automaticamente
        db_path = st.sidebar.text_input(
            "Caminho do Banco Access:",
            value=st.session_state.db_path,
            key="db_path"
        )
        
        temp_report_path = st.sidebar.text_input(
            "Caminho do Relatório Temporário:",
            value=st.session_state.temp_report_path,
            key="temp_report_path"
        )
        
        reports_dir = st.sidebar.text_input(
            "Diretório de Relatórios:",
            value=st.session_state.reports_dir,
            key="reports_dir"
        )
        
        # Upload de arquivo de configuração
        config_file = st.sidebar.file_uploader(
            "Upload arquivo config.ini (opcional):",
            type=['ini'],
            key="config_upload"
        )
        
        if config_file:
            try:
                config_content = config_file.read().decode('utf-8')
                st.sidebar.success("✅ Configuração carregada!")
                st.session_state.config_content = config_content
            except Exception as e:
                st.sidebar.error(f"❌ Erro ao ler configuração: {e}")
        
        st.sidebar.markdown('</div>', unsafe_allow_html=True)
        
        # Seção de Opções Avançadas
        st.sidebar.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.sidebar.markdown("### 🔧 Opções Avançadas")
        
        # Widgets gerenciam automaticamente com keys
        debug_mode = st.sidebar.checkbox(
            "Modo Debug", 
            value=st.session_state.debug_mode, 
            key="debug_mode"
        )
        save_backup = st.sidebar.checkbox(
            "Salvar Backup", 
            value=st.session_state.save_backup, 
            key="save_backup"
        )
        auto_refresh = st.sidebar.checkbox(
            "Auto-refresh (30s)", 
            value=st.session_state.auto_refresh, 
            key="auto_refresh"
        )
        
        # Batch size para processamento
        batch_size = st.sidebar.slider(
            "Tamanho do lote:",
            min_value=5,
            max_value=50,
            value=st.session_state.batch_size,
            step=5,
            key="batch_size"
        )
        
        st.sidebar.markdown('</div>', unsafe_allow_html=True)
        
        # Informações do Sistema
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 📋 Informações")
        
        status_icon = '🟡 Processando' if st.session_state.processing else '🟢 Pronto'
        
        st.sidebar.info(f"""
        **Última Execução:** {st.session_state.last_execution or 'Nunca'}
        
        **Status:** {status_icon}
        
        **Logs:** {len(st.session_state.execution_log)} entradas
        """)
    
    def render_main_dashboard(self):
        """Renderiza dashboard principal"""
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            success_count = len([log for log in st.session_state.execution_log if log.get('status') == 'success'])
            delta_success = 1 if st.session_state.execution_log and st.session_state.execution_log[-1].get('status') == 'success' else 0
            st.metric(
                label="📊 Relatórios Gerados",
                value=success_count,
                delta=delta_success
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            error_count = len([log for log in st.session_state.execution_log if log.get('status') == 'error'])
            delta_error = 1 if st.session_state.execution_log and st.session_state.execution_log[-1].get('status') == 'error' else 0
            st.metric(
                label="⚠️ Erros",
                value=error_count,
                delta=delta_error
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            current_data = st.session_state.selected_date or datetime.now().date()
            st.metric(
                label="📅 Data Atual",
                value=current_data.strftime('%d/%m/%Y')
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col4:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            avg_time = "~3.2 min" if st.session_state.execution_log else "N/A"
            st.metric(
                label="🕐 Tempo Médio",
                value=avg_time,
                help="Tempo médio de execução baseado em execuções anteriores"
            )
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Seção de verificação de arquivos
        st.markdown("## 🔍 Verificação de Arquivos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📁 Status dos Arquivos")
            
            # Acessa os valores diretamente do session_state (gerenciados pelos widgets)
            files_to_check = {
                "Banco Access": st.session_state.get('db_path', ''),
                "Relatório Temp": st.session_state.get('temp_report_path', ''),
                "Diretório Reports": st.session_state.get('reports_dir', '')
            }
            
            for file_name, file_path in files_to_check.items():
                if file_path and os.path.exists(file_path):
                    st.success(f"✅ {file_name}: Encontrado")
                elif file_path:
                    st.error(f"❌ {file_name}: Não encontrado")
                else:
                    st.warning(f"⚠️ {file_name}: Caminho não definido")
        
        with col2:
            st.markdown("### 🖥️ Status do Sistema")
            
            # Verificações básicas do sistema
            checks = {
                "Python": sys.version.split()[0],
                "Streamlit": st.__version__,
                "Pandas": pd.__version__,
                "Sistema": os.name
            }
            
            for check_name, check_value in checks.items():
                st.info(f"ℹ️ {check_name}: {check_value}")
    
    def render_execution_section(self):
        """Renderiza seção de execução do relatório"""
        st.markdown("## 🚀 Execução do Relatório")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("### Configuração Atual")
            
            # Mostra configuração atual - acessa valores do session_state
            config_info = {
                "Data": st.session_state.selected_date.strftime('%d/%m/%Y') if st.session_state.selected_date else "Carregar do Excel",
                "Modo Debug": "✅" if st.session_state.get('debug_mode', False) else "❌",
                "Backup": "✅" if st.session_state.get('save_backup', True) else "❌",
                "Tamanho do Lote": st.session_state.get('batch_size', 10),
                "Banco Access": "✅" if os.path.exists(st.session_state.get('db_path', '')) else "❌"
            }
            
            config_df = pd.DataFrame(list(config_info.items()), columns=['Parâmetro', 'Valor'])
            st.dataframe(config_df, use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown("### Ações")
            
            # Botão principal de execução
            if st.button("▶️ Gerar Relatório", type="primary", use_container_width=True, disabled=st.session_state.processing):
                self.execute_report()
            
            if st.button("🔄 Limpar Logs", use_container_width=True):
                st.session_state.execution_log = []
                st.rerun()
            
            if st.button("📥 Download Config", use_container_width=True):
                self.download_config()
        
        # Mostra progresso se estiver processando
        if st.session_state.processing:
            with st.container():
                st.markdown("### 🔄 Processando...")
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Simula progresso
                steps = [
                    "Inicializando...",
                    "Conectando ao banco de dados...",
                    "Executando query principal...",
                    "Processando FIDCs...",
                    "Processando fundos Qore...",
                    "Gerando relatório final...",
                    "Salvando arquivos...",
                    "Finalizando..."
                ]
                
                for i, step in enumerate(steps):
                    progress = (i + 1) / len(steps)
                    progress_bar.progress(progress)
                    status_text.text(f"📋 {step}")
                    time.sleep(0.5)
                
                st.session_state.processing = False
                st.success("✅ Relatório gerado com sucesso!")
                st.rerun()
    
    def execute_report(self):
        """Executa o relatório"""
        try:
            st.session_state.processing = True
            
            # Simula execução do relatório
            report = st.session_state.report_generator
            
            # Configura data se fornecida
            if st.session_state.selected_date:
                report.input_date = st.session_state.selected_date
                report.input_date_str = st.session_state.selected_date.strftime("%m/%d/%Y")
            
            # Executa relatório (simulado)
            success, result = report.executar()
            
            if success:
                self.log_execution("success", "Relatório gerado com sucesso")
                st.session_state.current_data = result
            else:
                self.log_execution("error", f"Erro na geração: {result}")
            
            st.session_state.last_execution = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            
        except Exception as e:
            st.session_state.processing = False
            self.log_execution("error", f"Erro inesperado: {str(e)}")
            st.error(f"❌ Erro inesperado: {str(e)}")
    
    def log_execution(self, status, message):
        """Registra execução no log"""
        log_entry = {
            'timestamp': datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            'status': status,
            'message': message,
            'date': st.session_state.selected_date.strftime('%d/%m/%Y') if st.session_state.selected_date else 'Excel'
        }
        
        st.session_state.execution_log.append(log_entry)
        
        # Mantém apenas os últimos 50 logs
        if len(st.session_state.execution_log) > 50:
            st.session_state.execution_log = st.session_state.execution_log[-50:]
    
    def download_config(self):
        """Gera download da configuração atual"""
        config = configparser.ConfigParser()
        
        config['PATHS'] = {
            'db_path': st.session_state.get('db_path', ''),
            'temp_report_path': st.session_state.get('temp_report_path', ''),
            'reports_dir': st.session_state.get('reports_dir', '')
        }
        
        config['PROCESSING'] = {
            'batch_size': str(st.session_state.get('batch_size', 10)),
            'debug_mode': str(st.session_state.get('debug_mode', False)),
            'save_backup': str(st.session_state.get('save_backup', True))
        }
        
        # Converte para string
        config_string = io.StringIO()
        config.write(config_string)
        config_content = config_string.getvalue()
        
        st.download_button(
            label="📥 Download config.ini",
            data=config_content,
            file_name=f"config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.ini",
            mime="text/plain"
        )
    
    def render_logs_section(self):
        """Renderiza seção de logs"""
        st.markdown("## 📋 Histórico de Execuções")
        
        if not st.session_state.execution_log:
            st.info("Nenhuma execução registrada ainda.")
            
            # Botão para adicionar logs de exemplo
            if st.button("➕ Adicionar Logs de Exemplo"):
                self.add_sample_logs()
                st.rerun()
            return
        
        # Controles de filtro
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col2:
            status_filter = st.selectbox(
                "Filtrar por status:",
                ["Todos", "Sucesso", "Erro", "Aviso"],
                key="status_filter"
            )
        
        with col3:
            if st.button("📥 Download Logs"):
                self.download_logs()
        
        # Aplica filtro
        filtered_logs = st.session_state.execution_log.copy()
        if status_filter != "Todos":
            status_map = {"Sucesso": "success", "Erro": "error", "Aviso": "warning"}
            filtered_logs = [log for log in filtered_logs if log.get('status') == status_map.get(status_filter)]
        
        # Mostra logs
        st.markdown("### Últimas Execuções")
        for log in reversed(filtered_logs[-10:]):  # Últimos 10
            status_class = f"status-{log.get('status', 'info')}"
            icon = {"success": "✅", "error": "❌", "warning": "⚠️"}.get(log.get('status'), "ℹ️")
            
            st.markdown(f"""
            <div class="{status_class}">
                <strong>{icon} {log.get('timestamp')}</strong><br>
                📅 Data: {log.get('date', 'N/A')}<br>
                📝 {log.get('message', 'Sem mensagem')}
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
    
    def add_sample_logs(self):
        """Adiciona logs de exemplo para demonstração"""
        sample_logs = [
            {"status": "success", "message": "Relatório gerado com sucesso", "date": "27/10/2025"},
            {"status": "error", "message": "Erro de conexão com banco", "date": "26/10/2025"},
            {"status": "success", "message": "Relatório gerado com sucesso", "date": "25/10/2025"},
            {"status": "warning", "message": "Alguns dados não encontrados", "date": "24/10/2025"},
            {"status": "success", "message": "Relatório gerado com sucesso", "date": "23/10/2025"}
        ]
        
        for log in sample_logs:
            log['timestamp'] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            st.session_state.execution_log.append(log)
    
    def download_logs(self):
        """Gera download dos logs"""
        if st.session_state.execution_log:
            logs_df = pd.DataFrame(st.session_state.execution_log)
            csv = logs_df.to_csv(index=False)
            
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"execution_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    def render_analytics_section(self):
        """Renderiza seção de analytics"""
        st.markdown("## 📈 Analytics")
        
        if not st.session_state.execution_log:
            st.info("Dados insuficientes para analytics.")
            if st.button("➕ Gerar Dados de Exemplo"):
                self.add_sample_logs()
                st.rerun()
            return
        
        # Prepara dados
        logs_df = pd.DataFrame(st.session_state.execution_log)
        logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'], format='%d/%m/%Y %H:%M:%S')
        logs_df['date_only'] = logs_df['timestamp'].dt.date
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gráfico de execuções por dia
            daily_counts = logs_df.groupby('date_only').size().reset_index(name='count')
            
            fig_daily = px.line(
                daily_counts, 
                x='date_only', 
                y='count',
                title='📊 Execuções por Dia',
                labels={'date_only': 'Data', 'count': 'Número de Execuções'}
            )
            fig_daily.update_layout(height=400)
            st.plotly_chart(fig_daily, use_container_width=True)
        
        with col2:
            # Gráfico de status
            status_counts = logs_df['status'].value_counts()
            
            colors = {
                'success': '#28a745',
                'error': '#dc3545', 
                'warning': '#ffc107'
            }
            
            fig_status = px.pie(
                values=status_counts.values,
                names=status_counts.index,
                title='📋 Distribuição de Status',
                color_discrete_map=colors
            )
            fig_status.update_layout(height=400)
            st.plotly_chart(fig_status, use_container_width=True)
        
        # Tabela de estatísticas
        st.markdown("### 📊 Estatísticas Gerais")
        
        total_executions = len(logs_df)
        success_count = len(logs_df[logs_df['status'] == 'success'])
        error_count = len(logs_df[logs_df['status'] == 'error'])
        success_rate = (success_count / total_executions * 100) if total_executions > 0 else 0
        
        stats = {
            "Total de Execuções": total_executions,
            "Sucessos": success_count,
            "Erros": error_count,
            "Taxa de Sucesso": f"{success_rate:.1f}%",
            "Primeira Execução": logs_df['timestamp'].min().strftime('%d/%m/%Y %H:%M:%S'),
            "Última Execução": logs_df['timestamp'].max().strftime('%d/%m/%Y %H:%M:%S')
        }
        
        stats_df = pd.DataFrame(list(stats.items()), columns=['Métrica', 'Valor'])
        st.dataframe(stats_df, use_container_width=True, hide_index=True)
        
        # Dados do último relatório
        if st.session_state.current_data is not None:
            st.markdown("### 📊 Dados do Último Relatório")
            st.dataframe(st.session_state.current_data, use_container_width=True)
    
    def render_integration_section(self):
        """Renderiza seção de integração com código real"""
        st.markdown("## 🔗 Integração com Código Real")
        
        st.info("""
        **Esta é uma versão de demonstração.** Para integrar com o código real do relatório:
        
        1. Coloque o arquivo `report_diario_fundos.py` no mesmo diretório
        2. Substitua a classe `MockReportGenerator` pela importação real
        3. Configure os caminhos corretos dos arquivos
        """)
        
        st.markdown("### 📝 Código de Integração")
        
        integration_code = '''
# Substitua esta linha no início do arquivo:
from report_diario_fundos import ReportDiarioFundos

# E substitua a inicialização:
if 'report_generator' not in st.session_state:
    st.session_state.report_generator = ReportDiarioFundos()

# No método execute_report(), substitua por:
def execute_report(self):
    try:
        st.session_state.processing = True
        
        # Carrega workbook de origem
        workbook_origem_path = st.session_state.get('workbook_origem_path')
        wb_origem = load_workbook(workbook_origem_path, keep_vba=True, data_only=False)
        
        # Executa relatório real
        report = st.session_state.report_generator
        success = report.executar(wb_origem)
        
        if success:
            self.log_execution("success", "Relatório gerado com sucesso")
        else:
            self.log_execution("error", "Erro na geração do relatório")
            
        wb_origem.close()
        
    except Exception as e:
        self.log_execution("error", f"Erro: {str(e)}")
    finally:
        st.session_state.processing = False
        '''
        
        st.markdown(f'<div class="code-block">{integration_code}</div>', unsafe_allow_html=True)
        
        # Download do código de integração
        st.download_button(
            label="📥 Download Código de Integração",
            data=integration_code,
            file_name="integration_code.py",
            mime="text/plain"
        )
    
    def run(self):
        """Executa a aplicação principal"""
        # Auto-refresh se habilitado
        if st.session_state.get('auto_refresh', False) and not st.session_state.processing:
            time.sleep(30)
            st.rerun()
        
        # Renderiza interface
        self.render_header()
        self.render_sidebar()
        
        # Tabs principais
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🏠 Dashboard", 
            "🚀 Execução", 
            "📋 Logs", 
            "📈 Analytics",
            "🔗 Integração"
        ])
        
        with tab1:
            self.render_main_dashboard()
        
        with tab2:
            self.render_execution_section()
        
        with tab3:
            self.render_logs_section()
        
        with tab4:
            self.render_analytics_section()
            
        with tab5:
            self.render_integration_section()

def main():
    """Função principal"""
    app = StreamlitReportApp()
    app.run()

if __name__ == "__main__":
    main()
