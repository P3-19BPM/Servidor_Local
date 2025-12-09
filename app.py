import os
from flask import Flask, send_from_directory, render_template_string, request, redirect, url_for, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)

# --- CONFIGURAÇÕES ---
DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
PASTA_ARQUIVOS = os.path.join(DIRETORIO_BASE, 'arquivos')
app.secret_key = 'segredo_pmmg_19bpm_v2'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * \
    1024  # Aumentei para 500MB (vídeos/PPTs pesados)

# Cria a pasta se não existir
if not os.path.exists(PASTA_ARQUIVOS):
    os.makedirs(PASTA_ARQUIVOS)

# --- TEMPLATE HTML COMPLETO ---
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Repositório 19º BPM</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body { background-color: #f4f6f9; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        
        /* Cabeçalho */
        .header-bg { 
            background: linear-gradient(135deg, #003366 0%, #00509e 100%); 
            color: white; 
            padding: 20px 0; 
            margin-bottom: 25px; 
            box-shadow: 0 4px 10px rgba(0,0,0,0.15); 
        }

        /* Cartão do Arquivo */
        .file-card { 
            transition: all 0.2s ease-in-out; 
            border: 1px solid #e1e4e8; 
            border-radius: 10px; 
            position: relative;
            overflow: hidden;
        }
        .file-card:hover { 
            transform: translateY(-4px); 
            box-shadow: 0 10px 20px rgba(0,0,0,0.1); 
            border-color: #00509e;
        }

        /* Ícones Específicos */
        .icon-box { font-size: 3rem; margin-bottom: 12px; }
        .icon-pdf { color: #dc3545; }         /* Vermelho */
        .icon-img { color: #0dcaf0; }         /* Ciano */
        .icon-word { color: #0d6efd; }        /* Azul */
        .icon-excel { color: #198754; }       /* Verde */
        .icon-ppt { color: #fd7e14; }         /* Laranja */
        .icon-default { color: #6c757d; }     /* Cinza */

        .file-name { 
            font-weight: 600; 
            font-size: 0.9rem; 
            color: #333;
            white-space: nowrap; 
            overflow: hidden; 
            text-overflow: ellipsis; 
            padding: 0 10px;
        }
        
        /* Botões de Filtro */
        .filter-btn-group .btn { border-radius: 20px; margin: 0 2px; font-size: 0.9rem; }
        .filter-btn-group .btn.active { font-weight: bold; box-shadow: 0 2px 5px rgba(0,0,0,0.2); }

        /* Modal e Alertas */
        .alert-floating { position: fixed; top: 20px; right: 20px; z-index: 9999; min-width: 300px; }
    </style>
</head>
<body>

    <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
          {% if messages %}
            <div class="alert-floating">
            {% for category, message in messages %}
              <div class="alert alert-{{ category }} alert-dismissible fade show shadow" role="alert">
                <strong>Notificação:</strong> {{ message }}
                <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
              </div>
            {% endfor %}
            </div>
          {% endif %}
        {% endwith %}
    </div>

    <div class="header-bg">
        <div class="container d-flex justify-content-between align-items-center">
            <div class="d-flex align-items-center">
                <i class="fas fa-server fa-2x me-3"></i>
                <div>
                    <h3 class="mb-0 fw-bold">Servidor P3</h3>
                    <small style="opacity: 0.8">19º Batalhão de Polícia Militar</small>
                </div>
            </div>
            <button class="btn btn-light shadow-sm fw-bold" data-bs-toggle="modal" data-bs-target="#uploadModal">
                <i class="fas fa-plus-circle text-primary"></i> Adicionar Arquivo
            </button>
        </div>
    </div>

    <div class="container">
        <div class="row mb-4 align-items-center">
            <div class="col-md-5 mb-3 mb-md-0">
                <div class="input-group">
                    <span class="input-group-text bg-white border-end-0"><i class="fas fa-search text-muted"></i></span>
                    <input type="text" id="searchInput" class="form-control border-start-0 ps-0" placeholder="Digite para filtrar instantaneamente...">
                </div>
            </div>
            
            <div class="col-md-7 text-md-end filter-btn-group">
                <button type="button" class="btn btn-outline-secondary active" onclick="filterFiles('all', this)">Todos</button>
                <button type="button" class="btn btn-outline-danger" onclick="filterFiles('pdf', this)"><i class="fas fa-file-pdf"></i> PDF</button>
                <button type="button" class="btn btn-outline-info" onclick="filterFiles('img', this)"><i class="fas fa-image"></i> Img/SVG</button>
                <button type="button" class="btn btn-outline-success" onclick="filterFiles('excel', this)"><i class="fas fa-file-excel"></i> Planilhas</button>
                <button type="button" class="btn btn-outline-primary" onclick="filterFiles('word', this)"><i class="fas fa-file-word"></i> Docs</button>
                <button type="button" class="btn btn-outline-warning text-dark" onclick="filterFiles('ppt', this)"><i class="fas fa-file-powerpoint"></i> Apres.</button>
            </div>
        </div>

        <hr class="text-muted mb-4">

        <div class="row g-3" id="fileList">
            {% for arquivo in arquivos %}
            <div class="col-xl-2 col-lg-3 col-md-4 col-sm-6 file-item" data-name="{{ arquivo.nome.lower() }}" data-type="{{ arquivo.tipo }}">
                <div class="card h-100 file-card bg-white" onclick="window.open('/arquivos/{{ arquivo.nome }}', '_blank')">
                    <div class="card-body text-center p-3">
                        <div class="icon-box">
                            {% if arquivo.tipo == 'pdf' %} <i class="fas fa-file-pdf icon-pdf"></i>
                            {% elif arquivo.tipo == 'img' %} <i class="fas fa-file-image icon-img"></i>
                            {% elif arquivo.tipo == 'excel' %} <i class="fas fa-file-excel icon-excel"></i>
                            {% elif arquivo.tipo == 'word' %} <i class="fas fa-file-word icon-word"></i>
                            {% elif arquivo.tipo == 'ppt' %} <i class="fas fa-file-powerpoint icon-ppt"></i>
                            {% else %} <i class="fas fa-file icon-default"></i>
                            {% endif %}
                        </div>
                        <h6 class="file-name" title="{{ arquivo.nome }}">{{ arquivo.nome }}</h6>
                        <small class="text-muted" style="font-size: 0.75rem;">{{ arquivo.tamanho }}</small>
                    </div>
                </div>
            </div>
            {% endfor %}
            
            {% if not arquivos %}
            <div class="col-12 text-center py-5">
                <i class="fas fa-cloud-upload-alt fa-3x text-muted mb-3"></i>
                <h5 class="text-muted">Nenhum arquivo no servidor.</h5>
            </div>
            {% endif %}
        </div>
        
        <div id="noResults" class="text-center py-5 d-none">
            <h5 class="text-muted">Nenhum arquivo encontrado com esse nome.</h5>
        </div>

    </div>

    <div class="modal fade" id="uploadModal" tabindex="-1">
        <div class="modal-dialog modal-dialog-centered">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">Upload de Arquivo</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <form action="/upload" method="post" enctype="multipart/form-data">
                    <div class="modal-body">
                        <div class="mb-3">
                            <label class="form-label">Tipos suportados: PDF, Imagens, Office, CSV</label>
                            <input class="form-control" type="file" name="file" required>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="submit" class="btn btn-primary w-100">Enviar para o Servidor</button>
                    </div>
                </form>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Função de filtro principal
        function filterFiles(type, btn) {
            // Gerencia botões (visual)
            if(btn) {
                document.querySelectorAll('.filter-btn-group .btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
            } else {
                // Se chamado sem botão, descobre qual está ativo
                type = getTypeFromActiveButton();
            }

            const searchVal = document.getElementById('searchInput').value.toLowerCase();
            const items = document.querySelectorAll('.file-item');
            let visibleCount = 0;

            items.forEach(item => {
                const itemType = item.getAttribute('data-type');
                const itemName = item.getAttribute('data-name');
                
                // Lógica de Tipo
                let typeMatch = false;
                if (type === 'all') typeMatch = true;
                else if (type === 'pdf' && itemType === 'pdf') typeMatch = true;
                else if (type === 'img' && itemType === 'img') typeMatch = true;
                else if (type === 'excel' && itemType === 'excel') typeMatch = true;
                else if (type === 'word' && itemType === 'word') typeMatch = true;
                else if (type === 'ppt' && itemType === 'ppt') typeMatch = true;

                // Lógica de Busca (Funciona com 1 caractere)
                const searchMatch = itemName.includes(searchVal);

                if (typeMatch && searchMatch) {
                    item.classList.remove('d-none');
                    visibleCount++;
                } else {
                    item.classList.add('d-none');
                }
            });

            // Mostra mensagem se não achar nada
            const noResults = document.getElementById('noResults');
            if (visibleCount === 0 && items.length > 0) noResults.classList.remove('d-none');
            else noResults.classList.add('d-none');
        }

        function getTypeFromActiveButton() {
            const activeBtn = document.querySelector('.filter-btn-group .btn.active');
            const text = activeBtn.innerText.trim();
            if (text.includes('PDF')) return 'pdf';
            if (text.includes('Img')) return 'img';
            if (text.includes('Planilhas')) return 'excel';
            if (text.includes('Docs')) return 'word';
            if (text.includes('Apres')) return 'ppt';
            return 'all';
        }

        // Event listener para digitação (keyup)
        document.getElementById('searchInput').addEventListener('keyup', () => {
            filterFiles(null, null); // Chama o filtro mantendo a categoria ativa
        });
    </script>
</body>
</html>
'''

# --- BACKEND ---


def identificar_tipo(extensao):
    ext = extensao.lower()
    if ext == 'pdf':
        return 'pdf'
    if ext in ['png', 'jpg', 'jpeg', 'gif', 'bmp', 'svg', 'webp']:
        return 'img'
    if ext in ['xlsx', 'xls', 'csv', 'ods']:
        return 'excel'
    if ext in ['docx', 'doc', 'rtf', 'txt']:
        return 'word'
    if ext in ['pptx', 'ppt']:
        return 'ppt'
    return 'outro'


def obter_info_arquivos():
    lista_arquivos = []
    if os.path.exists(PASTA_ARQUIVOS):
        for nome in os.listdir(PASTA_ARQUIVOS):
            caminho_completo = os.path.join(PASTA_ARQUIVOS, nome)
            if os.path.isfile(caminho_completo):
                ext = nome.split('.')[-1] if '.' in nome else ''
                tipo = identificar_tipo(ext)

                tamanho = os.path.getsize(caminho_completo) / 1024
                str_tamanho = f"{tamanho:.0f} KB"
                if tamanho > 1024:
                    str_tamanho = f"{tamanho/1024:.1f} MB"

                lista_arquivos.append(
                    {'nome': nome, 'tipo': tipo, 'tamanho': str_tamanho})
    return lista_arquivos


@app.route('/')
def index():
    arquivos = obter_info_arquivos()
    return render_template_string(HTML_TEMPLATE, arquivos=arquivos)


@app.route('/arquivos/<path:filename>')
def serve_arquivo(filename):
    return send_from_directory(PASTA_ARQUIVOS, filename)


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        return redirect(request.url)

    if file:
        filename = secure_filename(file.filename)
        caminho_salvar = os.path.join(PASTA_ARQUIVOS, filename)
        if not os.path.exists(caminho_salvar):
            file.save(caminho_salvar)
            flash(f'Arquivo "{filename}" enviado com sucesso!', 'success')
        else:
            flash(f'O arquivo "{filename}" já existe!', 'danger')

        return redirect(url_for('index'))


if __name__ == '__main__':
    print("--- SERVIDOR RODANDO NA PORTA 5050 ---")
    app.run(host='0.0.0.0', port=5050, debug=True)
