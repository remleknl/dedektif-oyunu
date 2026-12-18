"""Vaka sonu ekranı: sonuç damgası, yıldız ve rütbe, istatistikler ve vaka raporu."""
from __future__ import annotations

from textwrap import dedent

import streamlit as st

from db.db import get_connection, get_session, get_suspect
from engine.clue_engine import get_collected_clues
from engine.contradiction import get_caught_contradictions
from ui.theme import esc, raw_html, stars_html

# Senaryoya özel kapanış metinleri. Katilin adı her zaman veritabanından
# (suspects.is_killer) okunur; burada yalnızca olayın anlatımı durur.
SCENARIO_EPILOGUES = {
    "easy_karaca": dedent(
        """
        **Kurban:** Selim Karaca

        **Olayın Gerçek Yüzü:**
        Yıllardır malikânenin bakım ve koleksiyon harcamalarından sorumlu olan asistan ve kâhya
        **Banu Tekin**, faturaları şişirerek gizlice zimmetine para geçiriyordu. Selim Karaca
        o akşam bu usulsüzlüğü fark edip sabah polise gideceğini söyleyince köşeye sıkışan Banu,
        kızının utanç duymamasını isteyen Selim Bey'in tereddüdünü de fırsat bilerek harekete geçti.

        Mutfak çizelgesine göre saat 23.00'te çalışma odasına kahve servisi yaptı ve kilerdeki
        zirai böcek zehrini fincana karıştırıp boş şişeyi dolabın arkasına sakladı. Ardından kendi
        bildiği şifreyle kasayı açarak zimmet belgelerini ve dekontları karıştırdı; hırsızlık süsü
        vermek için de ortalığı dağıttı. Fincandaki acı badem kokusu zehrin kahveye sonradan
        katıldığını gösteriyordu.

        Şoför **Murat Çelik** o gece balkon kapısından gizlice içeri girmişti ve bunu
        sakladı; ancak cinayetle bir ilgisi yoktu. **Aylin Karaca** ise babasının
        yırtılmış mektubu yüzünden şüphe çekse de masumdu.
        """
    ),
    "medium_vaka": dedent(
        """
        **Kurban:** Tarık Aksoy (Yönetmen)

        **Olayın Gerçek Yüzü:**
        Yıllar önce kaleme aldığı özgün senaryonun Tarık Aksoy tarafından sahiplenildiğini ve
        prömiyer afişinden adının tamamen silindiğini öğrenen yardımcı yönetmen **Defne Yılmaz**,
        kusursuz görünen bir elektrik kazası planladı. Yapımcı Kenan Demir'den ödünç aldığı
        **Yedek Yönetim Kartı** ile saat 21.38'de kumanda odasına girip kaçak akım rölesini
        siyah elektrik bandıyla devre dışı bıraktı; ardından teknisyen Emre'nin çantasından
        aldığı kablo soyucuyla sahnedeki mikrofon hattını soyup zemine su döktü.

        İşini aceleyle tamamlarken hem sigorta panosunun kapağında hem de kostüm deposundaki çöp
        kovasına attığı kablo soyucunun sapında her zaman kullandığı **kırmızı keçeli kalemin**
        mürekkep izini bıraktı.

        Işık teknisyeni **Emre Kaya** kumar borçlarını kapatmak için yedek projektör lensini
        çalmaya çalışıyordu, başrol oyuncusu **Selin Arslan** ise kadrodan çıkarılma öfkesiyle
        tehdit notu yazmıştı; ancak ikisinin de cinayetle bir ilgisi yoktu.
        """
    ),
    "hard_vaka": dedent(
        """
        **Kurban:** Sir Alistair Croft (Ünlü Kaşif ve Antikacı)

        **Olayın Gerçek Yüzü:**
        Yıllarca çözdüğü antik kilit ve şifre sistemlerinin Sir Alistair Croft tarafından kendi
        keşfi gibi Kraliyet Cemiyeti'ne tescillendiğini öğrenen özel asistan **Elias Vance**,
        tarikat laneti süsü verilmiş kusursuz bir mekanik cinayet kurguladı. Sir Alistair'in
        adada ölüme terk ettiği **Kaptan Julian Blackwood** ile anlaşarak, adadan getirilen
        ölümcül tropik bitki özü dolu mühürlü kil çömleği ve çalınan eserin tam ağırlık
        bilgisini (**412 gram**) temin etti.

        Elias, gizli çalışma odasındaki cam fanusun tabanına basınca duyarlı pirinç bir yay
        tuzağı yerleştirip çömleği bu mekanizmaya bağladı; suçu Dr. Graves'e yıkmak için de
        revirden çaldığı **Ouroboros rozetini** masaya bıraktı. Gece yarısı gönderilen sahte
        tarikat uyarı notuyla paniğe kapılan Sir Alistair, içeriden üç sürgüyle kilitlediği
        odada eseri korumak için fanustan kaldırdığı an mühür kırıldı ve ölümcül gazı
        soluyarak hayatını kaybetti.

        **Kaptan Blackwood** arka kapıdan yalnızca eseri geri almak için beklemiş, **Dr. Graves**
        şantaj korkusuyla gizli cemiyet üyeliğini saklamış, **Lady Beatrice** ise sahte kimliği
        ifşa olmasın diye gece yarısı Fransa'ya kaçmaya çalışmıştı; ancak cinayetin beyni ve
        tetikleyicisi **Elias Vance**'ti.
        """
    ),
}

RANKS = {3: "BAŞKOMİSER", 2: "KOMİSER", 1: "DEDEKTİF", 0: "ÇAYLAK"}

_CSS = """
<style>
.end-hero { text-align: center; padding: 26px 0 8px 0; }
.end-hero .stamp { font-size: 46px; padding: 6px 26px; border-width: 5px; }
.end-hero .won { color: #68d391; }
.end-hero .lost { color: #f56565; }
.end-rank { font-family: 'Cinzel', serif; font-weight: 900; color: #f6e05e; font-size: 22px; letter-spacing: 6px; margin-top: 6px; }
.end-line { font-family: 'Special Elite', monospace; color: #cbd5e0; font-size: 16px; margin-top: 8px; }
.stat { text-align: center; }
.stat .v { font-family: 'Cinzel', serif; font-weight: 900; font-size: 34px; color: #f6e05e; }
.stat .l { color: #a0aec0; font-size: 12px; letter-spacing: 2px; }
.st-key-report {
    background:
        repeating-linear-gradient(0deg, rgba(0,0,0,0.025) 0 1px, transparent 1px 26px),
        radial-gradient(ellipse at 30% 20%, #f4ead1 0%, #ece0c2 60%, #d9c9a3 100%);
    border-radius: 4px; padding: 26px 32px; margin-top: 20px;
    box-shadow: 0 18px 40px rgba(0,0,0,0.6), inset 0 0 40px rgba(120,90,40,0.18);
}
.st-key-report p, .st-key-report li, .st-key-report strong, .st-key-report h3 {
    color: #2b2118 !important; font-family: 'Special Elite', monospace;
}
.st-key-report p { font-size: 16px; line-height: 1.7; }
.st-key-report h3 { font-family: 'Cinzel', serif !important; letter-spacing: 2px; }
</style>
"""


def _killer_name(scenario_key: str) -> str:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT name FROM suspects WHERE scenario_key = ? AND is_killer = 1 LIMIT 1",
            (scenario_key,),
        ).fetchone()
    return row["name"] if row else "Bilinmiyor"


def _confront_attempts(session_id: int) -> int:
    """Delil sunma denemesi sayısı: her "Delili Sun" bir sorgu kaydı bırakır.

    Büyüteç tıklaması sayfayı yenileyip tarayıcı oturumunu sıfırladığı için sayaç
    oturumda değil, veritabanındaki kayıtlardan hesaplanır.
    """
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM session_interrogations WHERE session_id = ?", (session_id,)
        ).fetchone()[0]


def _totals(scenario_key: str) -> tuple[int, int]:
    from ui.game_guide import _scenario_totals

    return _scenario_totals(scenario_key)


def score(is_won: bool, clues: int, total_clues: int, caught: int, total_caught: int) -> int:
    """Yıldız: kazanmak 1, tüm çelişkiler +1, tüm deliller +1. Kaybeden 0 yıldız alır."""
    if not is_won:
        return 0
    return 1 + int(total_caught > 0 and caught >= total_caught) + int(total_clues > 0 and clues >= total_clues)


def show_end(on_replay) -> None:
    """Vaka sonu ekranı. on_replay: 'Yeniden Oyna'ya basınca çağrılır."""
    st.markdown(_CSS, unsafe_allow_html=True)
    session_id = st.session_state.get("session_id")
    session_row = get_session(session_id) if session_id else None

    if session_row is None or session_row["status"] == "active":
        st.info("Bu vaka henüz sonuçlanmadı.")
        if st.button("Vakaya Dön"):
            st.session_state.page = "game" if session_row else "home"
            st.rerun()
        return

    scenario_key = session_row["scenario_key"]
    is_won = session_row["status"] == "won"
    accused = get_suspect(session_row["accusation_suspect_id"]) if session_row["accusation_suspect_id"] else None
    accused_name = accused["name"] if accused else "Bilinmiyor"
    killer_name = _killer_name(scenario_key)

    collected = get_collected_clues(session_id)
    contradictions = get_caught_contradictions(session_id)
    total_clues, total_contradictions = _totals(scenario_key)
    stars = score(is_won, len(collected), total_clues, len(contradictions), total_contradictions)

    verdict = '<span class="stamp stamp-slam won">VAKA ÇÖZÜLDÜ</span>' if is_won else \
        '<span class="stamp stamp-slam lost">KATİL KAÇTI</span>'
    line = (f"{esc(accused_name)} kelepçelendi. Adalet yerini buldu." if is_won
            else f"{esc(accused_name)} masumdu. Gerçek katil karanlığa karıştı.")
    raw_html(f"""
        <div class="end-hero">
            {verdict}
            <div style="margin-top:22px">{stars_html(stars)}</div>
            <div class="end-rank">RÜTBE · {RANKS[stars]}</div>
            <div class="end-line">{line}</div>
        </div>
    """)

    s1, s2, s3 = st.columns(3)
    for col, value, label in (
        (s1, f"{len(collected)}/{total_clues}", "BULUNAN DELİL"),
        (s2, f"{len(contradictions)}/{total_contradictions}", "YAKALANAN YALAN"),
        (s3, str(max(0, _confront_attempts(session_id) - len(contradictions))), "BOŞA SUNULAN DELİL"),
    ):
        with col:
            st.markdown(f'<div class="g-panel stat"><div class="v">{value}</div><div class="l">{label}</div></div>',
                        unsafe_allow_html=True)

    with st.container(key="report"):
        st.markdown("### VAKA RAPORU")
        st.markdown(f"Suçladığın kişi: **{accused_name}**  \nGerçek katil: **{killer_name}**")
        epilogue = SCENARIO_EPILOGUES.get(scenario_key)
        if epilogue:
            st.markdown(epilogue)

    c1, c2 = st.columns(2)
    with c1:
        with st.expander(f"🔍 Toplanan deliller ({len(collected)})"):
            for clue in collected:
                st.markdown(f"- **{clue['name']}:** *{clue['description']}*")
            if not collected:
                st.caption("Hiç delil toplanmadı.")
    with c2:
        with st.expander(f"⚡ Yakalanan yalanlar ({len(contradictions)})"):
            for item in contradictions:
                st.markdown(f"- {item['explanation']}")
            if not contradictions:
                st.caption("Hiçbir yalan yakalanmadı.")

    st.write("")
    _, c_btn, _ = st.columns([1, 1.4, 1])
    with c_btn:
        if st.button("🔄 Yeniden Oyna", width="stretch", type="primary"):
            on_replay()