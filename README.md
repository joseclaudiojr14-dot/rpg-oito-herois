# A Lenda dos Oito Heróis — primeira versão

## O que já funciona
- Oito fichas iniciais com HP, EN, atributos, nível e XP.
- Links individuais com chave aleatória por personagem.
- Painel do narrador protegido por um endereço secreto.
- Narrador publica a história e acontecimentos.
- Narrador adiciona monstros, aplica dano e remove monstros.
- Jogadores veem os monstros ativos e executam habilidades disponíveis.
- Rolagens D6 automáticas para ações implementadas.
- HP dos monstros e EN dos personagens são atualizados no banco SQLite.
- Histórico básico de ações.

## Executar no computador
1. Instale Python 3.10 ou superior.
2. Abra o terminal nesta pasta.
3. Execute:
   `pip install -r requirements.txt`
4. Defina um segredo de narrador:
   - Windows PowerShell: `$env:RPG_ADMIN_TOKEN="escolha-uma-chave-longa"`
   - macOS/Linux: `export RPG_ADMIN_TOKEN="escolha-uma-chave-longa"`
5. Execute:
   `streamlit run app.py`
6. Abra o endereço local mostrado pelo Streamlit e entre no painel:
   `http://localhost:8501/?narrador=SUA_CHAVE`

No painel do narrador, aba **Links**, informe o endereço público do aplicativo para gerar os oito links individuais.

## Publicar online
Você pode publicar o repositório em um serviço compatível com Streamlit (por exemplo, Streamlit Community Cloud). Configure `RPG_ADMIN_TOKEN` em **App settings → Secrets**:

```toml
RPG_ADMIN_TOKEN = "substitua-por-uma-chave-longa-e-secreta"
```

## Atenção importante sobre armazenamento
Esta primeira versão usa SQLite em arquivo local. Em hospedagens gratuitas com sistema de arquivos efêmero, os dados podem ser apagados quando o aplicativo reiniciar ou for redeployado. Para uso real e persistente por vários jogadores, a próxima etapa deve migrar o banco para Supabase/PostgreSQL e ativar atualização em tempo real. Não use esta versão SQLite como única cópia permanente das fichas.

## Limitações desta primeira versão
- O narrador precisa adicionar XP e ouro manualmente.
- Efeitos complexos de grupo, buffs por várias rodadas, veneno, imobilização, fases de chefão e inventário detalhado ainda não estão totalmente automatizados.
- A rolagem de ataque e defesa é automática para habilidades ofensivas implementadas; o narrador ainda controla a sequência narrativa e os turnos.
- O acesso por link sem senha significa que qualquer pessoa que receba o link do personagem pode abrir aquela ficha. Não publique os links em locais públicos.
- Para a primeira inicialização, as chaves dos personagens são geradas e guardadas no banco. Preserve o arquivo `rpg_oito_herois.db` se executar localmente.

## Reinicializar o jogo
Para começar uma campanha limpa, pare o aplicativo e apague `rpg_oito_herois.db`. Ao iniciar novamente, as oito fichas serão recriadas com os atributos iniciais.
