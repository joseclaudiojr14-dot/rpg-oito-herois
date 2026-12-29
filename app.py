import os
import random
import sqlite3
from pathlib import Path
from urllib.parse import urlencode

import streamlit as st

APP_DIR = Path(__file__).parent
DB_PATH = Path(os.getenv("RPG_DB_PATH", APP_DIR / "rpg_oito_herois.db"))

st.set_page_config(page_title="A Lenda dos Oito Heróis", page_icon="⚔️", layout="wide")

HEROES = [
    ("Bruxo", 24, 2, 2, 6, 3, 4, 20),
    ("Cavaleiro", 35, 6, 6, 1, 2, 3, 8),
    ("Ferreiro", 32, 5, 5, 2, 2, 3, 10),
    ("Monge", 28, 4, 4, 3, 6, 4, 15),
    ("Sacerdote", 26, 2, 3, 6, 2, 4, 18),
    ("Atirador de Elite", 24, 3, 3, 2, 5, 6, 12),
    ("Elfo", 25, 3, 3, 4, 6, 6, 15),
    ("Bardo", 25, 2, 3, 5, 4, 5, 16),
]

ABILITIES = {
    "Bruxo": [
        ("Bola de Fogo", 4, "attack", "MAG", "fire"),
        ("Escudo Arcano", 3, "defend", "MAG", "arcane"),
        ("Raio Congelante", 4, "attack", "MAG", "ice"),
        ("Prisão das Trevas", 6, "attack", "MAG", "dark"),
        ("Cataclismo Arcano", 9, "ultimate", "MAG", "arcane"),
    ],
    "Cavaleiro": [
        ("Golpe Devastador", 3, "attack", "FOR", "physical"),
        ("Defesa Impenetrável", 3, "defend", "DEF", "physical"),
        ("Corte Duplo", 5, "double", "FOR", "physical"),
        ("Provocação Real", 5, "taunt", "FOR", "physical"),
        ("Julgamento Real", 8, "ultimate", "FOR", "physical"),
    ],
    "Ferreiro": [
        ("Martelo Esmagador", 3, "attack", "FOR", "physical"),
        ("Reforço de Armadura", 4, "buff", "FOR", "physical"),
        ("Impacto de Forja", 5, "heavy", "FOR", "physical"),
        ("Armadura de Batalha", 6, "team_buff", "FOR", "physical"),
        ("Martelo dos Titãs", 7, "ultimate", "FOR", "physical"),
    ],
    "Monge": [
        ("Punho do Dragão", 3, "attack", "FOR", "physical"),
        ("Reflexo Espiritual", 3, "defend", "AGI", "spirit"),
        ("Sequência dos Cinco Golpes", 5, "double", "FOR", "physical"),
        ("Meditação Suprema", 5, "heal_self", "MAG", "spirit"),
        ("Dragão Celestial", 7, "ultimate", "FOR", "spirit"),
    ],
    "Sacerdote": [
        ("Luz Sagrada", 4, "attack", "MAG", "holy"),
        ("Cura Divina", 5, "heal", "MAG", "holy"),
        ("Escudo da Fé", 5, "buff", "MAG", "holy"),
        ("Ressurreição", 8, "revive", "MAG", "holy"),
        ("Milagre Divino", 9, "ultimate_heal", "MAG", "holy"),
    ],
    "Atirador de Elite": [
        ("Tiro Perfurante", 3, "attack", "PER", "ranged"),
        ("Tiro Imobilizador", 4, "stun", "PER", "ranged"),
        ("Chuva de Flechas", 5, "multi", "PER", "ranged"),
        ("Tiro Mortal", 6, "heavy", "PER", "ranged"),
        ("Flecha do Extermínio", 7, "ultimate", "PER", "ranged"),
    ],
    "Elfo": [
        ("Flecha Encantada", 3, "attack", "PER", "nature"),
        ("Passo Fantasma", 3, "defend", "AGI", "nature"),
        ("Flecha das Raízes", 5, "stun", "PER", "nature"),
        ("Espírito da Floresta", 6, "heal", "MAG", "nature"),
        ("Fúria da Natureza", 8, "ultimate", "PER", "nature"),
    ],
    "Bardo": [
        ("Canção da Guerra", 4, "buff", "MAG", "music"),
        ("Melodia Curativa", 5, "heal", "MAG", "music"),
        ("Canção da Coragem", 5, "buff", "MAG", "music"),
        ("Melodia do Destino", 6, "reroll", "MAG", "music"),
        ("Sinfonia dos Deuses", 9, "ultimate_buff", "MAG", "music"),
    ],
}

def db():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS heroes(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, token TEXT UNIQUE,
      hp INTEGER, max_hp INTEGER, en INTEGER, max_en INTEGER,
      forca INTEGER, defesa INTEGER, magia INTEGER, agilidade INTEGER, percepcao INTEGER,
      level INTEGER DEFAULT 1, xp INTEGER DEFAULT 0, gold INTEGER DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS monsters(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, hp INTEGER, max_hp INTEGER,
      forca INTEGER, defesa INTEGER, magia INTEGER, active INTEGER DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS events(
      id INTEGER PRIMARY KEY AUTOINCREMENT, message TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS log(
      id INTEGER PRIMARY KEY AUTOINCREMENT, message TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    count = con.execute("SELECT COUNT(*) FROM heroes").fetchone()[0]
    if count == 0:
        import secrets
        for name, hp, fo, de, ma, ag, pe, en in HEROES:
            con.execute(
                """INSERT INTO heroes(name,token,hp,max_hp,en,max_en,forca,defesa,magia,agilidade,percepcao)
                VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (name, secrets.token_urlsafe(12), hp, hp, en, en, fo, de, ma, ag, pe)
            )
        con.execute("INSERT INTO events(message) VALUES(?)", ("Bem-vindos à campanha A Lenda dos Oito Heróis!",))
    con.commit()
    con.close()

def log(message):
    con = db()
    con.execute("INSERT INTO log(message) VALUES(?)", (message,))
    con.commit()
    con.close()

def get_hero_by_token(token):
    con = db()
    row = con.execute("SELECT * FROM heroes WHERE token=?", (token,)).fetchone()
    con.close()
    return row

def get_hero(name):
    con = db()
    row = con.execute("SELECT * FROM heroes WHERE name=?", (name,)).fetchone()
    con.close()
    return row

def roll(n=1):
    return [random.randint(1, 6) for _ in range(n)]

def update_hero(hero_id, **fields):
    allowed = {"hp","en","xp","gold","level","max_hp","max_en","forca","defesa","magia","agilidade","percepcao"}
    fields = {k:v for k,v in fields.items() if k in allowed}
    if not fields:
        return
    sql = ", ".join(f"{k}=?" for k in fields)
    con = db()
    con.execute(f"UPDATE heroes SET {sql} WHERE id=?", (*fields.values(), hero_id))
    con.commit()
    con.close()

def publish(message):
    con = db()
    con.execute("INSERT INTO events(message) VALUES(?)", (message,))
    con.commit()
    con.close()

def get_active_monsters():
    con = db()
    rows = con.execute("SELECT * FROM monsters WHERE active=1 ORDER BY id DESC").fetchall()
    con.close()
    return rows

def get_events():
    con = db()
    rows = con.execute("SELECT message,created_at FROM events ORDER BY id DESC LIMIT 12").fetchall()
    con.close()
    return rows

def get_logs():
    con = db()
    rows = con.execute("SELECT message,created_at FROM log ORDER BY id DESC LIMIT 20").fetchall()
    con.close()
    return rows

init_db()

# Admin access is a secret URL token. Configure RPG_ADMIN_TOKEN in Streamlit secrets/env.
try:
    admin_token = st.secrets.get("RPG_ADMIN_TOKEN", os.getenv("RPG_ADMIN_TOKEN", ""))
except Exception:
    admin_token = os.getenv("RPG_ADMIN_TOKEN", "")
params = st.query_params
is_admin = bool(admin_token) and params.get("narrador") == admin_token

st.title("⚔️ A Lenda dos Oito Heróis")
st.caption("RPG de mesa online • fichas individuais • dados D6 • controle do narrador")

if is_admin:
    st.subheader("👑 Painel do Narrador")
    st.success("Acesso de narrador ativo.")
    tab_hist, tab_mon, tab_her, tab_links = st.tabs(["📜 História", "👹 Monstros", "🧙 Heróis", "🔗 Links"])
    with tab_hist:
        story = st.text_area("Escreva a narração ou o acontecimento", height=130, placeholder="A névoa cobre a estrada...")
        if st.button("Publicar para os jogadores", type="primary"):
            if story.strip():
                publish(story.strip())
                log("Narrador publicou: " + story.strip())
                st.success("História publicada.")
    with tab_mon:
        with st.form("new_monster"):
            mname = st.text_input("Nome do monstro")
            c1,c2,c3,c4 = st.columns(4)
            mhp = c1.number_input("HP", 1, 9999, 20)
            mfor = c2.number_input("FOR", 0, 99, 3)
            mdef = c3.number_input("DEF", 0, 99, 2)
            mmag = c4.number_input("MAG", 0, 99, 0)
            add = st.form_submit_button("Adicionar monstro à batalha")
            if add and mname.strip():
                con = db()
                con.execute("INSERT INTO monsters(name,hp,max_hp,forca,defesa,magia) VALUES(?,?,?,?,?,?)",
                            (mname.strip(),mhp,mhp,mfor,mdef,mmag))
                con.commit()
                con.close()
                log(f"Narrador adicionou {mname.strip()} ({mhp} HP).")
                st.success("Monstro adicionado.")
        monsters = get_active_monsters()
        if monsters:
            st.markdown("**Monstros ativos**")
            for m in monsters:
                with st.container(border=True):
                    st.write(f"**{m['name']}** — {m['hp']}/{m['max_hp']} HP | FOR {m['forca']} | DEF {m['defesa']} | MAG {m['magia']}")
                    a,b = st.columns(2)
                    dmg = a.number_input("Dano recebido", min_value=0, max_value=9999, value=0, key=f"dmg_{m['id']}")
                    if b.button("Aplicar dano", key=f"apply_{m['id']}"):
                        newhp = max(0, m["hp"]-int(dmg))
                        con = db()
                        con.execute("UPDATE monsters SET hp=?, active=? WHERE id=?", (newhp, 0 if newhp == 0 else 1, m["id"]))
                        con.commit()
                        con.close()
                        log(f"{m['name']} recebeu {dmg} de dano e ficou com {newhp} HP.")
                        if newhp == 0:
                            st.success(f"{m['name']} derrotado!")
                        st.rerun()
                    if st.button("Remover monstro", key=f"remove_{m['id']}"):
                        con = db()
                        con.execute("UPDATE monsters SET active=0 WHERE id=?", (m["id"],))
                        con.commit()
                        con.close()
                        st.rerun()
    with tab_her:
        con = db()
        heroes = con.execute("SELECT * FROM heroes ORDER BY id").fetchall()
        con.close()
        for h in heroes:
            with st.expander(f"{h['name']} — Nv. {h['level']} | {h['hp']}/{h['max_hp']} HP"):
                c1,c2,c3 = st.columns(3)
                hpv = c1.number_input("Definir HP",0,h["max_hp"],h["hp"],key=f"ahp{h['id']}")
                env = c2.number_input("Definir EN",0,h["max_en"],h["en"],key=f"aen{h['id']}")
                xpv = c3.number_input("Adicionar XP",0,99999,0,key=f"axp{h['id']}")
                if st.button("Salvar ficha",key=f"saveh{h['id']}"):
                    update_hero(h["id"],hp=int(hpv),en=int(env),xp=h["xp"]+int(xpv))
                    log(f"Narrador atualizou a ficha de {h['name']}.")
                    st.success("Ficha atualizada.")
                    st.rerun()
    with tab_links:
        st.info("Troque o endereço abaixo pelo endereço público do seu aplicativo depois da publicação.")
        base_url = st.text_input("Endereço público do aplicativo", value="https://SEU-APP.streamlit.app")
        con = db()
        heroes = con.execute("SELECT name,token FROM heroes ORDER BY id").fetchall()
        con.close()
        for h in heroes:
            url = base_url.rstrip("/") + "/?" + urlencode({"personagem":h["name"],"chave":h["token"]})
            st.code(url)
        st.caption("Guarde este link de narrador em segredo. Os links dos personagens dão acesso somente à respectiva ficha.")
    st.divider()
    st.subheader("📚 Últimos registros")
    for item in get_logs():
        st.caption(f"{item['created_at']} — {item['message']}")
    st.stop()

token = params.get("chave", "")
hero = get_hero_by_token(token) if token else None
if not hero:
    st.info("Entre pelo link individual fornecido pelo narrador para abrir a ficha do seu personagem.")
    st.subheader("Oito heróis da campanha")
    cols = st.columns(4)
    for i, (name,*_) in enumerate(HEROES):
        cols[i%4].markdown(f"**{name}**")
    st.stop()

st.subheader(f"🛡️ {hero['name']} — Nível {hero['level']}")
st.caption("Esta ficha é individual. As ações e rolagens são registradas automaticamente.")

# Refresh control
if st.button("🔄 Atualizar ficha e acontecimentos"):
    st.rerun()

c1,c2,c3 = st.columns(3)
c1.metric("❤️ HP", f"{hero['hp']} / {hero['max_hp']}")
c2.metric("🔵 EN", f"{hero['en']} / {hero['max_en']}")
c3.metric("⭐ XP", hero["xp"])
st.progress(max(0,min(1,hero["hp"]/hero["max_hp"] if hero["max_hp"] else 0)), text="Vida")
st.progress(max(0,min(1,hero["en"]/hero["max_en"] if hero["max_en"] else 0)), text="Energia")

stats = st.columns(5)
for col, label, value in zip(stats, ["FOR","DEF","MAG","AGI","PER"], [hero["forca"],hero["defesa"],hero["magia"],hero["agilidade"],hero["percepcao"]]):
    col.metric(label, value)

st.divider()
st.subheader("🎲 Suas ações")
abilities = ABILITIES[hero["name"]]
available = []
for idx, (name,cost,kind,attr,school) in enumerate(abilities):
    level_req = 1 if idx < 2 else (3 if idx == 2 else (5 if idx == 3 else 5))
    if hero["level"] >= level_req:
        available.append((name,cost,kind,attr,school))
with st.form("action_form"):
    action_names = [f"{a[0]} — custo {a[1]} EN" for a in available]
    chosen = st.selectbox("Escolha uma habilidade", action_names)
    target_rows = get_active_monsters()
    target_names = [f"{m['name']} (ID {m['id']})" for m in target_rows]
    target = st.selectbox("Alvo", target_names) if target_names else None
    submit = st.form_submit_button("Executar ação e rolar dados", type="primary")
if submit:
    current = get_hero_by_token(token)
    ability = available[action_names.index(chosen)]
    name,cost,kind,attr,school = ability
    if current["en"] < cost:
        st.error("Energia insuficiente para essa habilidade.")
    elif current["hp"] <= 0:
        st.error("Seu personagem está incapacitado e não pode agir.")
    else:
        stat = {"FOR":current["forca"],"DEF":current["defesa"],"MAG":current["magia"],"AGI":current["agilidade"],"PER":current["percepcao"]}[attr]
        new_en = current["en"] - cost
        output = [f"**{current['name']} usou {name}!**", f"Custo: {cost} EN. Energia restante: {new_en}."]
        if kind in ("attack","heavy","stun","ultimate","multi","double"):
            if not target:
                st.error("O narrador ainda não colocou monstros na batalha.")
            else:
                mid = int(target.split("ID ")[1].rstrip(")"))
                con = db()
                monster = con.execute("SELECT * FROM monsters WHERE id=? AND active=1",(mid,)).fetchone()
                con.close()
                if not monster:
                    st.error("Esse alvo não está mais ativo. Atualize a ficha.")
                else:
                    dice = roll(2)
                    attack = sum(dice)+stat
                    defense_dice = roll(1)
                    defense = defense_dice[0]+monster["defesa"]
                    damage_die = roll(1)[0]
                    bonus = 8 if kind=="ultimate" and current["name"]=="Bruxo" else 9 if kind=="ultimate" and current["name"]=="Atirador de Elite" else 8 if kind=="ultimate" and current["name"] in ("Cavaleiro","Elfo") else 7 if kind=="ultimate" else 5 if kind=="heavy" else 3 if name=="Impacto de Forja" else 0
                    damage_attr = current["magia"] if current["name"] in ("Bruxo","Sacerdote","Elfo") else stat
                    damage = damage_die + damage_attr + bonus
                    output += [f"Rolagem de ataque: {dice[0]} + {dice[1]} + {stat} = **{attack}**.",
                               f"Defesa do monstro: {defense_dice[0]} + {monster['defesa']} = **{defense}**."]
                    if attack > defense:
                        new_mhp = max(0, monster["hp"]-damage)
                        con = db()
                        con.execute("UPDATE monsters SET hp=?,active=? WHERE id=?",(new_mhp,0 if new_mhp==0 else 1,mid))
                        con.commit()
                        con.close()
                        output.append(f"Acertou! Dano: {damage}. {monster['name']} ficou com {new_mhp}/{monster['max_hp']} HP.")
                        if new_mhp == 0:
                            output.append(f"🏆 {monster['name']} foi derrotado! O narrador poderá distribuir XP e ouro.")
                    else:
                        output.append("O ataque foi bloqueado!")
                    update_hero(current["id"],en=new_en)
                    log(f"{current['name']} usou {name} contra {monster['name']}.")
                    st.success("Ação resolvida.")
                    for line in output:
                        st.write(line)
                    st.rerun()
        elif kind in ("defend",):
            dice=roll(2)
            result=sum(dice)+stat
            update_hero(current["id"],en=new_en)
            log(f"{current['name']} usou {name}: defesa {result}.")
            st.success(f"Defesa rolada: {dice[0]} + {dice[1]} + {stat} = {result}. Energia restante: {new_en} EN.")
        elif kind in ("heal","heal_self"):
            die=roll(1)[0]
            amount=die+stat+(3 if name=="Cura Divina" else 0)
            healed=min(current["max_hp"],current["hp"]+amount)
            update_hero(current["id"],en=new_en,hp=healed)
            log(f"{current['name']} usou {name} e recuperou {healed-current['hp']} HP.")
            st.success(f"Rolagem: {die} + {stat} = {die+stat}. HP recuperado: {healed-current['hp']}.")
        elif kind in ("buff","team_buff","ultimate_buff","ultimate_heal","revive","taunt","reroll"):
            update_hero(current["id"],en=new_en)
            log(f"{current['name']} usou {name}.")
            st.success(f"{name} ativada. Energia restante: {new_en} EN. Efeito registrado; efeitos de grupo e alvos especiais devem ser acompanhados pelo narrador nesta primeira versão.")
        else:
            update_hero(current["id"],en=new_en)
            st.success(f"{name} executada. Energia restante: {new_en} EN.")

st.divider()
st.subheader("👹 Inimigos ativos")
monsters = get_active_monsters()
if not monsters:
    st.info("Nenhum monstro foi colocado na batalha pelo narrador.")
for m in monsters:
    with st.container(border=True):
        st.write(f"**{m['name']}**")
        st.progress(max(0,min(1,m["hp"]/m["max_hp"] if m["max_hp"] else 0)), text=f"{m['hp']} / {m['max_hp']} HP")

st.subheader("📜 História e acontecimentos")
for event in get_events():
    with st.container(border=True):
        st.write(event["message"])
        st.caption(event["created_at"])

st.subheader("🎒 Inventário")
st.write(f"**Ouro:** {hero['gold']} MO")
st.caption("Nesta primeira versão, o narrador administra recompensas e itens pelo painel. O inventário completo será incluído na próxima versão.")
