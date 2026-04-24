document.addEventListener("DOMContentLoaded", async () => {
    const estadoSelect = document.getElementById('estadoSelect');
    const cidadeSelect = document.getElementById('cidadeSelect');

    if (!estadoSelect || !cidadeSelect) return;

    try {
        // Fetch Estados da API do próprio FastAPI
        const response = await fetch('/api/localidades/estados');
        const estados = await response.json();
        
        estadoSelect.innerHTML = '<option value="">Selecione um Estado</option>';
        estados.forEach(est => {
            const opt = document.createElement('option');
            opt.value = est.sigla;
            opt.textContent = est.nome;
            estadoSelect.appendChild(opt);
        });

        // Fetch Municípios baseado no Estado selecionado
        estadoSelect.addEventListener('change', async (e) => {
            const uf = e.target.value;
            if (!uf) {
                cidadeSelect.innerHTML = '<option value="">Selecione um Estado primeiro</option>';
                cidadeSelect.disabled = true;
                return;
            }
            
            cidadeSelect.disabled = false;
            cidadeSelect.innerHTML = '<option value="">Buscando municípios...</option>';

            const resCidades = await fetch(`/api/localidades/estados/${uf}/municipios`);
            const cidades = await resCidades.json();

            cidadeSelect.innerHTML = '<option value="">Selecione uma Cidade</option>';
            cidades.forEach(cid => {
                const opt = document.createElement('option');
                opt.value = cid.nome;
                opt.textContent = cid.nome;
                cidadeSelect.appendChild(opt);
            });
        });

    } catch (e) {
        console.error("Erro ao carregar dados do IBGE:", e);
        estadoSelect.innerHTML = '<option value="">Erro ao carregar. Tente novamente.</option>';
    }
});
