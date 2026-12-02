// app.js — Lógica do navegador do Agendador de Reels

// Testa publicação rápida via API
function testarPublicacao() {
    const video = document.getElementById('teste-video');
    const legenda = document.getElementById('teste-legenda');
    const resultado = document.getElementById('resultado-teste');

    // Limpa mensagens anteriores
    resultado.innerHTML = '';
    resultado.style.display = 'none';

    // Valida se o campo de vídeo existe e tem valor
    if (!video) {
        mostrarResultado(resultado, 'Erro: elemento de vídeo não encontrado.', 'erro');
        return;
    }

    if (!video.value) {
        mostrarResultado(resultado, 'Por favor, cole o link do vídeo.', 'erro');
        return;
    }

    // Valida se o link parece ser um URL HTTPS
    const urlPattern = /^https:\/\//i;
    if (!urlPattern.test(video.value)) {
        mostrarResultado(resultado, 'Digite um link HTTPS válido (ex: https://seu-site.com/video.mp4).', 'erro');
        return;
    }

    // Verifica se o link contém 'video' ou '.mp4'/.'mov'
    const lowerUrl = video.value.toLowerCase();
    if (!lowerUrl.includes('video') && !lowerUrl.endsWith('.mp4') && !lowerUrl.endsWith('.mov') && !lowerUrl.endsWith('.avi')) {
        // Apenas avisa, não impede: alguns links de CDN podem não conter a palavra 'video'
        mostrarResultado(resultado, 'Atenção: o link parece não ser um vídeo direto. Confirme se o link termina em .mp4, .mov ou contém "video".', 'aviso');
    } else {
        mostrarResultado(resultado, 'Publicando, aguarde...', 'carregando');
    }

    const btn = document.getElementById('btn-teste-rapido');
    if (btn) {
        btn.classList.add('loading');
        btn.disabled = true;
        btn.textContent = 'Publicando…';
    }

    const formData = new FormData();
    formData.append('video_url', video.value);
    formData.append('legenda', legenda ? legenda.value : '');

    fetch('/publicar-agora', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(dados => {
        if (resultado) {
            if (dados.sucesso) {
                mostrarResultado(resultado, `✅ Sucesso! Reel publicado. ID: ${dados.reel_id}`, 'sucesso');
            } else {
                mostrarResultado(resultado, `❌ Erro: ${dados.erro || 'desconhecido'}`, 'erro');
            }
        }
    })
    .catch(erro => {
        if (resultado) {
            mostrarResultado(resultado, `❌ Erro de conexão: ${erro.message}`, 'erro');
        }
    })
    .finally(() => {
        if (btn) {
            btn.classList.remove('loading');
            btn.disabled = false;
            btn.textContent = 'Publicar Agora';
        }
    });
}

// Marca item ativo na navegação (chamado pelos botões do bottom nav / menu lateral)
window.ativarAba = function(elemento, nomeAba) {
    document.querySelectorAll('nav button, nav a').forEach(item => {
        item.classList.remove('on', 'ativo');
    });
    if (elemento) {
        elemento.classList.add('on', 'ativo');
    }
};

// Atalhos de teclado para desktop
document.addEventListener('keydown', function(e) {
    // Alt + 1: Início
    // Alt + 2: Calendário
    // Alt + 3: Novo vídeo
    // Alt + 4: Biblioteca
    // Alt + 5: Gráficos
    if (e.altKey) {
        const map = {
            '1': '/',
            '2': '/calendario',
            '3': '/novo-video',
            '4': '/biblioteca',
            '5': '/graficos',
        };
        if (map[e.key]) {
            e.preventDefault();
            location.href = map[e.key];
        }
    }
});

// Detecção de mudanças não salvas em formulários
let formTemMudancas = false;

function marcarFormComoAlterado() {
    formTemMudancas = true;
}

function resetarFormMudancas() {
    formTemMudancas = false;
}

// Sistema de data/hora melhorado
// Atualiza display em tempo real quando data/hora mudam
document.addEventListener('DOMContentLoaded', function() {
    const dateInput = document.getElementById('sd');
    const timeInput = document.getElementById('st');
    const scheduledForInput = document.getElementById('scheduled_for');
    const scheduledDisplay = document.getElementById('scheduled-display');
    const scheduledDisplayText = document.getElementById('scheduled-display-text');
    
    function updateScheduledDisplay() {
        if (dateInput.value && timeInput.value) {
            const date = dateInput.value; // formato YYYY-MM-DD
            const time = timeInput.value; // formato HH:MM
            // Combina: YYYY-MM-DDTHH:MM
            const scheduled = date + 'T' + time;
            scheduledForInput.value = scheduled;
            
            // Valida se é data/hora futura
            const selectedDateTime = new Date(scheduled + ':00.000Z');
            const now = new Date();
            now.setMinutes(now.getMinutes() - now.getTimezoneOffset()); // ajustar para UTC
            
            if (selectedDateTime <= now) {
                // Data/hora no passado - marcar como inválida
                scheduledDisplay.style.display = 'none';
                // Pode-se aqui adicionar um efeito visual de erro
                return;
            }
            
            // Formatar display amigável
            const displayDate = new Intl.DateTimeFormat('pt-BR', {
                day: '2-digit',
                month: '2-digit',
                year: 'numeric'
            }).format(new Date(scheduled));
            
            const displayTime = new Intl.DateTimeFormat('pt-BR', {
                hour: '2-digit',
                minute: '2-digit'
            }).format(new Date(scheduled));
            
            scheduledDisplayText.textContent = `${displayDate} ${displayTime}`;
            scheduledDisplay.style.display = 'block';
        } else {
            scheduledDisplay.style.display = 'none';
        }
    }
    
    // Atualiza quando data ou hora mudam
    if (dateInput) dateInput.addEventListener('change', updateScheduledDisplay);
    if (timeInput) timeInput.addEventListener('change', updateScheduledDisplay);
});

// Confirma antes de navegar se houver mudanças não salvas
window.addEventListener('beforeunload', function(e) {
    if (formTemMudancas) {
        e.preventDefault();
        e.returnValue = '';
    }
});

// Confirma cancelamento de post via JavaScript
document.addEventListener('click', function(e) {
    const btn = e.target.closest('button[onclick*="cancelar"]');
    if (btn && !confirm('Tem certeza que deseja cancelar este agendamento?')) {
        e.preventDefault();
    }
});

// Função auxiliar: mostra resultado de teste com estilo
function mostrarResultado(elemento, texto, tipo) {
    if (!elemento) return;
    
    const icone = tipo === 'sucesso' ? '✅' : tipo === 'erro' ? '❌' : '⏳';
    const cor = tipo === 'sucesso' ? 'var(--cor-ok)' : tipo === 'erro' ? 'var(--cor-er)' : 'var(--cor-ac)';
    
    elemento.innerHTML = `<span class="spinner" style="${tipo === 'carregando' ? 'display: inline-block;' : 'display: none;'}"></span>${icone} ${texto}`;
    elemento.style.color = cor;
    elemento.style.backgroundColor = tipo === 'sucesso' ? 'var(--cor-success-bg)' : tipo === 'erro' ? 'var(--cor-error-bg)' : 'transparent';
    elemento.style.border = `1px solid ${tipo === 'sucesso' ? 'var(--cor-success-border)' : tipo === 'erro' ? 'var(--cor-error-border)' : 'transparent'}`;
    elemento.style.padding = '10px 16px';
    elemento.style.borderRadius = '8px';
    elemento.style.fontWeight = '500';
    elemento.style.marginTop = '12px';
    elemento.style.display = 'flex';
    elemento.style.alignItems = 'center';
    elemento.style.gap = '8px';
    elemento.style.borderRadius = '8px';
    elemento.style.marginTop = '12px';
}

// Validação visual de campos obrigatórios
document.addEventListener('blur', function(e) {
    if (e.target.required && e.target.value === '') {
        e.target.style.borderColor = 'var(--cor-er)';
        e.target.parentElement.classList.add('error');
    } else if (e.target.required && e.target.value !== '') {
        e.target.style.borderColor = 'var(--cor-hairline)';
        e.target.parentElement.classList.remove('error');
    }
}, true);

// Limpa estado de erro quando usuário começa a digitar
document.addEventListener('input', function(e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'SELECT') {
        e.target.style.borderColor = 'var(--cor-hairline)';
        e.target.parentElement.classList.remove('error');
        marcarFormComoAlterado();
    }
});

// Inicializa estado dos formulários na carga da página
document.addEventListener('DOMContentLoaded', function() {
    // Marca formulários que possuem dados iniciais
    document.querySelectorAll('form').forEach(form => {
        const inputs = form.querySelectorAll('input, textarea, select');
        let temValor = false;
        inputs.forEach(input => {
            if (input.value && input.value !== '') {
                temValor = true;
            }
        });
        if (temValor) {
            form.dataset.unsaved = 'true';
        }
    });
    
    // Aplica estado de carregamento inicial se houver erro ou sucesso na URL
    const resultadoEl = document.getElementById('resultado-teste');
    if (resultadoEl && resultadoEl.innerHTML) {
        const texto = resultadoEl.innerText || '';
        if (texto.includes('Sucesso')) {
            mostrarResultado(resultadoEl, texto, 'sucesso');
        } else if (texto.includes('Erro')) {
            mostrarResultado(resultadoEl, texto, 'erro');
        }
    }
});
