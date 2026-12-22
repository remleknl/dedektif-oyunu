PRAGMA foreign_keys = ON;

-- ── SENARYOLAR (KOLAY / ORTA / ZOR) ──────────────────────────────────────────
INSERT INTO scenarios (slug, level, title, summary, cover_image, is_ready) VALUES
('easy_karaca', 'KOLAY',
 'Karaca Malikânesi''ndeki Son Tablo',
 'Fırtına gecesi Selim Karaca çalışma odasında zehirlenmiş halde bulunur; kasadaki değerli broş kayıptır.',
 'room_calisma.jpg', 1),
('medium_vaka', 'ORTA',
 'Son Perde: Kırmızı Kadife',
 'Fırtınalı bir kış gecesi Tarihi Pera Sahnesi''nde yönetmen Tarık Aksoy sahnedeki mikrofona dokunduğu anda elektrik akımına kapılarak hayatını kaybeder.',
 'room_pera_sahne.jpeg', 1),
('hard_vaka', 'ZOR',
 'Apeiron''un Nefesi',
 '1889 Londra''sında ünlü antikacı Sir Alistair Croft, içeriden üç ağır sürgüyle kilitli bodrum çalışma odasında tek bir yara izi olmadan boğulmuş halde bulunur. Boş cam fanusun yanında paslı bir tarikat rozeti vardır.',
 'room_gizli_oda.jpeg', 1);

-- ── ODALAR (KOLAY - KARACA MALİKÂNESİ) ───────────────────────────────────────
INSERT INTO rooms (id, scenario_key, name, description, image_path, ambient_path, volume) VALUES
(1, 'easy_karaca', 'Çalışma Odası (Olay Yeri)',
 'Selim Karaca masasında zehirlenmiş olarak bulundu. Masadaki kahve ve açık kasa şüphe çekiyor.',
 'room_calisma.jpg', 'fireplace_ambient.mp3', 0.0005),
(2, 'easy_karaca', 'Mutfak',
 'Gece hazırlanan içeceklerin hazırlandığı yer. Kiler dolapları ve panolar incelenmeli.',
 'room_mutfak.jpg', 'kitchen_ambient.mp3', 0.0005),
(3, 'easy_karaca', 'Kütüphane',
 'Balkona açılan kapısıyla konağın dışarıya en savunmasız yeri. Yağmur ve rüzgar sesi içeri doluyor.',
 'room_kutuphane.jpg', 'clock_ambient.mp3', 0.0005);

-- ── İPUÇLARI (KOLAY - KARACA MALİKÂNESİ) ─────────────────────────────────────
INSERT INTO clues (id, room_id, ref_code, name, description, image_path, pos_top, pos_left, clue_type, is_key_clue) VALUES
-- Çalışma Odası (Olay Yeri)
(1, 1, 'VAKA-BULGU #01', 'Kırık Kahve Fincanı',
 'İnce porselen fincan mermer masanın kenarından düşüp çatlamış. Kenarındaki koyu kahve tortusundan keskin ve acı badem kokusu (siyanür türevi) yayılıyor. Zehir sonradan katılmış.',
 'clue_fincan.jpg', 75, 40, 'physical', 1),
(2, 1, 'VAKA-BULGU #02', 'Açık Kasa',
 'Ağır çelik gömme kasanın kapağı açık. Mandallarda hiçbir zorlama veya levye izi yok; şifre doğru çevrilerek içeriden açılmış. Zümrüt broşun kadife yuvası boş, yanındaki muhasebe ve bakım faturası klasörleri ise aceleyle karıştırılmış.',
 'clue_kasa.jpg', 45, 70, 'physical', 1),
(3, 1, 'VAKA-BULGU #03', 'Yırtılmış Mektup Parçası',
 'Masanın kenarındaki aceleyle yırtılmış kâğıt parçasında Selim Karaca''nın el yazısıyla şu ifade net bir şekilde okunuyor: ''Yıllardır güvendiğim birinin hesapları şişirip kasadan para çektiğine inanamıyorum... Sabah polise gideceğim ama bunu kimse öğrenmemeli, özellikle kızım...''',
 'clue_mektup.jpg', 85, 60, 'document', 1),

-- Mutfak
(4, 2, 'VAKA-BULGU #04', 'Temizlik Bezi & İlaç Şişesi',
 'Kiler dolabının arka köşesine tıkılmış koyu renkli cam şişe. Solmuş etiketinde kurukafa amblemi ve ''Zirai Böcek Zehri'' ibaresi zorlukla seçiliyor. İçi tamamen boşaltılmış, yanında ise kâhyaya ait lastik temizlik bezi duruyor.',
 'clue_zehir.jpg', 85, 60, 'physical', 1),
(5, 2, 'VAKA-BULGU #05', 'Saat Çizelgesi',
 'Mutfak panosuna iğnelenmiş servis kâğıdında Banu Tekin''in el yazısıyla belirgin bir kayıt var: ''23.00 - Çalışma odasına beyefendi için taze kahve servisi.''',
 'clue_cizelge.jpg', 40, 77, 'document', 1),

-- Kütüphane
(6, 3, 'VAKA-BULGU #06', 'Islak Palto & Çamurlu Ayakkabı İzi',
 'Balkon kapısı hafifçe aralık duruyor. Eşikten içeriye doğru 43 numara kaba dişli çamurlu iş botu izleri uzanıyor. Yanındaki askılıkta duran palto hâlâ sırılsıklam.',
 'clue_bot.jpg', 63, 40, 'physical', 1);

-- ── ŞÜPHELİLER (KOLAY - KARACA MALİKÂNESİ) ──────────────────────────────────
INSERT INTO suspects (id, scenario_key, name, description, is_killer, motive, alibi) VALUES
(1, 'easy_karaca', 'Banu Tekin',
 'Malikânede yıllardır gece servisi, mutfak ve evin bakım/harcama hesaplarından sorumlu kişisel asistan ve kâhya.',
 1,
 'Yıllardır şişirdiği bakım ve koleksiyon faturalarının Selim Karaca tarafından fark edilmesi ve sabah polise şikâyet edileceğini öğrenmesi.',
 'Gece kahve servisi yapmadığını ve mutfaktan hiç çıkmadığını öne sürüyor.'),
(2, 'easy_karaca', 'Aylin Karaca',
 'Selim Karaca''nın kızı.',
 0,
 'Babasıyla yaşadığı miras ve vasiyetname tartışmaları.',
 'Kasa şifresi ve mektup taslağıyla ilgili sorgulanabilir; gece 22.30''dan beri odasında olduğunu söylüyor.'),
(3, 'easy_karaca', 'Murat Çelik',
 'Malikânenin şoförü.',
 0,
 'Gece geç saatteki şüpheli hareketleri ve maddi sıkıntıları.',
 'Fırtına yüzünden garajda kaldığını ve binaya gece yarısına kadar hiç girmediğini söylüyor.');

-- ── İFADELER (KOLAY - KARACA MALİKÂNESİ) ────────────────────────────────────
INSERT INTO statements (id, suspect_id, trigger_type, trigger_clue, content, is_lie) VALUES
(1, 1, 'initial', NULL,
 'Beyefendiye saat 21.00''de bitki çayı götürdüm, sonra mutfakta işlerimle ilgilenip odama çekildim. Gece boyunca çalışma odasına kahve götürmedim.', 1),
(2, 1, 'after_clue', 5,
 'Tamam, çizelgede 23.00 yazıyor ama kahvenin içine bir şey atmadım! Hem beni neden suçluyorsunuz, yıllardır bu evin bütün faturalarını ve hesaplarını ben tuttum, Selim Bey''e hep sadık kaldım!', 1),
(3, 2, 'initial', NULL,
 'Babamın vasiyetinde veya kasasında gizli bir şey yoktu; akşam biraz tartıştık ama sonra odama çekildim.', 0),
(4, 3, 'initial', NULL,
 'Hava kötüydü ama gece yarısına kadar garajdaydım, binaya hiç girmedim.', 1);

-- ── ÇELİŞKİLER (KOLAY - KARACA MALİKÂNESİ) ──────────────────────────────────
INSERT INTO contradictions (statement_id, clue_id, explanation) VALUES
(1, 5, 'Saat çizelgesinde Banu Tekin''in el yazısıyla 23.00''te çalışma odasına kahve servisi kaydı bulunuyor; hiç kahve götürmediği ifadesi yalan.'),
(2, 4, 'Kilerdeki boş böcek zehri şişesinin yanında kâhyanın temizlik bezi bulundu; bu da zehirli kahve servisiyle Banu''yu doğrudan bağlıyor.'),
(4, 6, 'Kütüphanedeki balkon eşiğinde 43 numara çamurlu bot izi ve ıslak palto bulunuyor; binaya hiç girmediği ifadesi çürüdü.');


-- ══════════════════════════════════════════════════════════════════════════════
-- ORTA SEVİYE SENARYO: SON PERDE — KIRMIZI KADİFE (medium_vaka)
-- ══════════════════════════════════════════════════════════════════════════════

-- ── ODALAR (ORTA - TARİHİ PERA SAHNESİ) ───────────────────────────────────────
INSERT INTO rooms (id, scenario_key, name, description, image_path, ambient_path, volume) VALUES
(4, 'medium_vaka', 'Ana Sahne (Olay Yeri)',
 'Yönetmen Tarık Aksoy''un elektrik akımına kapıldığı tarihi sahne. Metal mikrofon standı ve yönetmen masası incelenmeli.',
 'room_pera_sahne.jpeg', 'stage_ambient.mp3', 0.00005),
(5, 'medium_vaka', 'Işık ve Ses Kumanda Odası',
 'Sahne elektriğinin ve ana sigorta panosunun yönetildiği kontrol odası. Dijital kartlı kapı sistemi burada.',
 'room_kumanda.jpeg', 'electric_hum.mp3', 0.00005),
(6, 'medium_vaka', 'Kulis ve Makyaj Odası',
 'Oyuncuların sahne öncesi hazırlandığı oda. Makyaj aynaları ve sahne arkası geçişi burada bulunuyor.',
 'room_kulis.jpeg', 'backstage_ambient.mp3', 0.00005),
(7, 'medium_vaka', 'Kostüm ve Malzeme Deposu',
 'Sahne kostümleri, yedek teknik ekipmanlar ve arka çıkış koridoruna açılan depo alanı.',
 'room_depo.jpeg', 'storage_ambient.mp3', 0.00005);

-- ── İPUÇLARI (ORTA - TARİHİ PERA SAHNESİ) ─────────────────────────────────────
INSERT INTO clues (id, room_id, ref_code, name, description, image_path, pos_top, pos_left, clue_type, is_key_clue) VALUES
-- Ana Sahne (room_id = 4)
(7, 4, 'PERA-BULGU #01', 'Soyulmuş Mikrofon Kablosu',
 'Metal mikrofon standının altındaki elektrik kablosu eskime nedeniyle aşınmamış; keskin bir kablo soyucuyla düzgün biçimde sıyrılıp metal gövdeye temas ettirilmiştir. Standın tam altında yeni dökülmüş bir su birikintisi var.',
 'clue_kablo.jpeg', 82, 50, 'physical', 1),
(8, 4, 'PERA-BULGU #02', 'Yırtık Senaryo Taslağı',
 'Yönetmen masasının altında buruşturulmuş sararmış bir sayfa. Köşesinde el yazısıyla ''D. Y. - 2022 Özgün Taslak'' ve kırmızı kalemle ''Adımı silersen bu oyun asla oynanmaz'' notu düşülmüş.',
 'clue_taslak.jpeg', 72, 20, 'document', 1),

-- Işık ve Ses Kumanda Odası (room_id = 5)
(9, 5, 'PERA-BULGU #03', 'Sabote Edilmiş Sigorta Panosu',
 'Elektrik kaçağında akımı anında kesmesi gereken kaçak akım rölesi siyah elektrik bandıyla sabitlenip devre dışı bırakılmış. Pano kapağının kenarında taze, kırmızı keçeli düzeltme kalemi mürekkebi lekesi var.',
 'clue_pano.jpeg', 38, 13, 'physical', 1),
(10, 5, 'PERA-BULGU #04', 'Kartlı Kapı Giriş Kaydı',
 'Kumanda odasının dijital giriş listesi: Teknisyen Emre''nin kartı 21.05''te çıkış yapmış. Saat 21.38''de ise ''Yedek Yönetim Kartı'' ile odaya girilmiş ve 21.41''de çıkılmış.',
 'clue_kart_kaydi.jpeg', 66, 58, 'document', 1),

-- Kulis ve Makyaj Odası (room_id = 6)
(11, 6, 'PERA-BULGU #05', 'Kulis Görevlisinin İfadesi',
 'Kulis görevlisi, saat 21.15''te başrol oyuncusu Selin''in yönetmen odasından sinirle çıktığını; ancak 21.30''dan elektrikler kesilene kadar makyaj odasında kendisi ve kostümcüyle birlikte beklediğini doğruluyor.',
 'clue_kulis_tanik.jpeg', 48, 78, 'witness', 0),
(12, 6, 'PERA-BULGU #06', 'İmzalanmamış Tehdit Notu',
 'Kulis aynasının kenarına sıkıştırılmış not: ''Yarın prömiyerde sahneye beni çıkarmazsan bütün basına gerçek yüzünü anlatırım!''',
 'clue_tehdit_notu.jpeg', 68, 33, 'document', 0),

-- Kostüm ve Malzeme Deposu (room_id = 7)
(13, 7, 'PERA-BULGU #07', 'Mürekkepli Kablo Soyucu',
 'Kostüm askılarının arkasındaki çöp kovasına atılmış yalıtımlı bir kablo soyucu. Sapında, sigorta panosundakiyle aynı kırmızı düzeltme kalemi mürekkebi bulaşmış.',
 'clue_kablo_soyucu.jpeg', 75, 45, 'physical', 1),
(14, 7, 'PERA-BULGU #08', 'Arka Kapı Güvenlik Tanıklığı',
 'Arka kapı görevlisi, saat 21.35''te ışık teknisyeni Emre''yi elinde tiyatroya ait yedek projektör lensi kutusuyla dışarıdaki bir araçla konuşurken gördüğünü söylüyor.',
 'clue_arka_kapi.jpeg', 52, 80, 'witness', 0);

-- ── ŞÜPHELİLER (ORTA - TARİHİ PERA SAHNESİ) ──────────────────────────────────
INSERT INTO suspects (id, scenario_key, name, description, is_killer, motive, alibi) VALUES
(4, 'medium_vaka', 'Emre Kaya',
 'Işık ve Ses Teknisyeni. Tiyatronun tüm elektrik ve sahne sisteminden sorumlu; ağır kumar borçları yüzünden zor durumda.',
 0,
 'Kumar borçları ve sahne elektrik sistemine tam erişimi.',
 'Saat 21.00''den elektrikler kesilene kadar kumanda odasından ayrılmadığını iddia ediyor.'),
(5, 'medium_vaka', 'Selin Arslan',
 'Başrol Oyuncusu. Yıllardır Tarık''ın oyunlarında başrol oynuyor; prömiyer öncesi kadrodan çıkarılacağı konuşuluyor.',
 0,
 'Prömiyer öncesi başrolden çıkarılma tehlikesi.',
 'Akşam hiç tartışmadıklarını ve 21.30''dan itibaren makyaj odasında replik çalıştığını söylüyor.'),
(6, 'medium_vaka', 'Kenan Demir',
 'Tiyatro Yapımcısı. Tiyatronun mali sorumlusu; salon borç altında ve oyun iptal olursa yüksek sigorta tazminatı alacak.',
 0,
 'Yüksek sigorta tazminatı ve mali çıkar çatışmaları.',
 'Oyunun tamamen Tarık''a ait olduğunu ve Yedek Yönetim Kartı''nın hep cebinde durduğunu öne sürüyor.'),
(7, 'medium_vaka', 'Defne Yılmaz',
 'Yardımcı Yönetmen. Tarık Aksoy''un eski öğrencisi ve sağ kolu; provalar boyunca notlarını kırmızı keçeli kalemle tutuyor.',
 1,
 '2022''de yazdığı özgün oyunun Tarık Aksoy tarafından çalınması ve sektörden silinme tehdidi.',
 '21.30''dan beri sahne arkasında kırmızı kalemiyle prova notu aldığını, kumanda odasına veya depoya hiç gitmediğini söylüyor.');

-- ── İFADELER (ORTA - TARİHİ PERA SAHNESİ) ────────────────────────────────────
INSERT INTO statements (id, suspect_id, trigger_type, trigger_clue, content, is_lie) VALUES
-- Emre Kaya (suspect_id = 4)
(5, 4, 'initial', NULL,
 'Saat 21.00''den elektrikler kesilene kadar kumanda odasından bir saniye bile ayrılmadım. Tesisat eski olduğu için talihsiz bir kaza yaşandı, benim bir ihmalim yok.', 1),
(6, 4, 'after_clue', 10,
 'Tamam, 21.05''te odadan çıktım! Borçlarımı kapatmak için depodaki yedek projektör lensini satacaktım, 21.35''te arka kapıdaydım. Güvenlik de beni gördü. Ama Tarık Bey''i ben öldürmedim! Bir de akşamdan beri alet çantamdaki kablo soyucuyu bulamıyorum, biri gizlice almış!', 0),

-- Selin Arslan (suspect_id = 5)
(7, 5, 'initial', NULL,
 'Tarık Bey ile aramızda hiçbir gerginlik yoktu, akşam da tartışmadık. Prova saatini beklerken makyaj odamda sessizce repliklerime çalışıyordum.', 1),
(8, 5, 'after_clue', 12,
 'Doğru, 21.15''te çok sert tartıştık çünkü beni prömiyer öncesi kadrodan çıkarıp genç bir oyuncuyu alacaktı. Ama 21.30''dan elektrikler kesilene kadar kulis görevlisi yanımdaydı, sahneye hiç yaklaşmadım. Zaten Tarık''a asıl öfkeli olan ben değildim; sabah yardımcı yönetmen Defne ile bir senaryo dosyası yüzünden birbirlerine girdiler!', 0),

-- Kenan Demir (suspect_id = 6)
(9, 6, 'initial', NULL,
 'Bu oyun tamamen Tarık''ın kendi kaleminden çıkma bir başyapıttır; ekipte onunla çıkar çatışması yaşayan kimse yoktu. Yedek yönetim kartı da hep benim cebimdedir, kimsede olamaz.', 1),
(10, 6, 'after_clue', 8,
 'Pekâlâ, oyunun aslında Defne''ye ait olduğunu biliyordum! Ama Tarık''ın adı bilet sattırıyordu, susması için Defne''ye baskı yaptık. Bir de... prova dökümlerini alması için akşamüstü Yedek Yönetim Kartımı Defne''ye ödünç vermiştim, henüz geri getirmedi!', 0),

-- Defne Yılmaz (suspect_id = 7 - Katil)
(11, 7, 'initial', NULL,
 'Tarık Hocam benim ustamdı, ona her şeyimi borçluyum. 21.30''dan beri sahne arkasında sadece kırmızı kalemimle prova notları alıyordum; kumanda odasına ya da kostüm deposuna hiç gitmedim, elektrik işinden de hiç anlamam.', 1),
(12, 7, 'after_clue', 13,
 'O kablo soyucuyu hayatımda görmedim! Tiyatroda kırmızı keçeli kalem kullanan tek kişi ben değilim, beni böyle bir şeyle suçlayamazsınız!', 1);

-- ── ÇELİŞKİLER (ORTA - TARİHİ PERA SAHNESİ) ──────────────────────────────────
INSERT INTO contradictions (statement_id, clue_id, explanation) VALUES
(5, 10, 'Kartlı kapı giriş kaydına göre Emre saat 21.05''te kumanda odasından çıkış yapmış; 21.00''den beri içeride kaldığı ifadesi yalan.'),
(7, 12, 'Kulis aynasındaki tehdit notu, Selin''in Tarık Aksoy ile hiçbir gerginlik yaşamadığı yönündeki ilk ifadesini çürütüyor.'),
(9, 8, 'Yırtık senaryo taslağındaki ''D. Y. - 2022 Özgün Taslak'' ibaresi, oyunun Tarık''a ait olduğu iddiasını yalanlıyor.'),
(11, 13, 'Çöp kovasındaki kablo soyucunun sapında Defne''nin kullandığı kırmızı düzeltme kalemi mürekkebi bulundu; depoya gitmediği ifadesi çürüdü.'),
(12, 9, 'Sigorta panosunun kapağındaki taze kırmızı mürekkep, kablo soyucudakiyle birebir aynı: röleyi devre dışı bırakan ve kabloyu soyan aynı kişi. Kumanda odasına 21.38''de Defne''ye ödünç verilen Yedek Yönetim Kartı ile girilmiş; kablo soyucuyu hiç görmediği sözü çöktü.');


-- ══════════════════════════════════════════════════════════════════════════════
-- ZOR SEVİYE SENARYO: APEİRON'UN NEFESİ (hard_vaka)
-- ══════════════════════════════════════════════════════════════════════════════

-- ── ODALAR (ZOR - CROFT MALİKÂNESİ, 1889 LONDRA) ──────────────────────────────
INSERT INTO rooms (id, scenario_key, name, description, image_path, ambient_path, volume) VALUES
(8, 'hard_vaka', 'Gizli Çalışma Odası (Bodrum)',
 'İçeriden üç ağır demir sürgüyle kilitlenmiş bodrum odası. Masanın ortasında kapağı açık boş cam fanus, yanında paslı bir rozet ve havada hafif acı badem kokusu var.',
 'room_gizli_oda.jpeg', 'hard_room_study.mp3', 0.00005),
(9, 'hard_vaka', 'Kriptografi ve Arşiv Odası',
 'Antik tablet kopyaları, şifre çözme defterleri ve mekanik kilit çizimleriyle dolu çalışma alanı. Kriptograf Elias Vance''in masası burada.',
 'room_arsiv.jpeg', 'hard_room_archive.mp3', 0.00005),
(10, 'hard_vaka', 'Dr. Graves''in Reviri ve Laboratuvarı',
 'Kimya şişeleri, damıtma düzenekleri, tıbbi kayıtlar ve kilitli nadir eser vitrinlerinin bulunduğu özel muayene odası.',
 'room_revir.jpeg', 'hard_room_infirmary.mp3', 0.00005),
(11, 'hard_vaka', 'Arka Avlu ve Liman Geçidi',
 'Londra sisinin çöktüğü taş avlu. Yağmurla ıslanmış bahçe yolu, malikânenin arka servis kapısı ve limana açılan demir geçit.',
 'room_arka_avlu.jpeg', 'rain_ambient.mp3', 0.00005);

-- ── İPUÇLARI (ZOR - CROFT MALİKÂNESİ) ────────────────────────────────────────
INSERT INTO clues (id, room_id, ref_code, name, description, image_path, pos_top, pos_left, clue_type, is_key_clue) VALUES
-- Gizli Çalışma Odası (room_id = 8)
(15, 8, 'CROFT-BULGU #01', 'Basınç Kalibrasyonlu Cam Fanus',
 'Apeiron''un Gözü''nün sergilendiği cam fanusun mermer tabanında sonradan oyulmuş ince bir yay yuvası ve ''412 gr'' kalibrasyon işareti var. Ağırlık kalktığı an alttaki haznenin mührünü kıran pirinç bir iğne mekanizması gizlenmiş.',
 'clue_fanus.jpeg', 70, 48, 'physical', 1),
(16, 8, 'CROFT-BULGU #02', 'Paslı Ouroboros Rozeti',
 'Boş fanusun hemen yanına bırakılmış, kuyruğunu yiyen yılan ve iç içe geçmiş göz sembollü eski demir rozet. Tozlu masanın aksine rozetin alt yüzü yeni silinmiş gibi tertemiz.',
 'clue_rozet.jpeg', 56, 70, 'physical', 0),
(17, 8, 'CROFT-BULGU #03', 'İsimsiz Tarikat Uyarı Notu',
 'Maktulün ceket cebinden çıkan buruşuk kâğıt: ''Apeiron Kardeşliği çalınanı geri almaya gece yarısı geliyor; esere dokunanın nefesi kesilecektir.'' Yazı makine değil, sol el taklidiyle titrek yazılmış.',
 'clue_tarikat_notu.jpeg', 80, 34, 'document', 0),

-- Kriptografi ve Arşiv Odası (room_id = 9)
(18, 9, 'CROFT-BULGU #04', 'Yaylı Kapan Taslağı ve Ağırlık Hesabı',
 'Elias Vance''in şifre defterinin arka sayfasına çizilmiş mekanik kesit planı. Çizimde cam fanusun taban ölçüsü, ''412 gram'' denge eşiği ve pirinç tetik iğnesinin açısı birebir hesaplanmış.',
 'clue_kapan_taslagi.jpeg', 75, 26, 'document', 1),
(19, 9, 'CROFT-BULGU #05', 'Kraliyet Cemiyeti Red Mektubu',
 'Elias Vance adına düzenlenmiş resmî yazı: ''Sunduğunuz antik kilit çözümlemeleri Sir Alistair Croft adına tescillendiğinden başvurunuz reddedilmiştir.'' Altına kırmızı mürekkeple ''Hakkım olanı alacağım'' yazılmış.',
 'clue_red_mektubu.jpeg', 62, 54, 'document', 1),
(20, 9, 'CROFT-BULGU #06', 'Sahte Fransız Pasaportu ve Mücevher Çantası',
 'Arşiv dolabının gizli bölmesinde Lady Beatrice adına sahte isimle düzenlenmiş yeni tarihli Fransa geçiş belgeleri ve seyahat kesesi. Yanındaki notta vapur kalkış saati ''00.30'' olarak işaretlenmiş.',
 'clue_pasaport.jpeg', 78, 86, 'document', 0),

-- Dr. Graves'in Reviri ve Laboratuvarı (room_id = 10)
(21, 10, 'CROFT-BULGU #07', 'Boş Koleksiyon Kutusu ve Cemiyet Defteri',
 'Dr. Graves''in kilitli cam vitrinindeki kadife kutulardan biri boş; etiketinde ''Ouroboros Tarikat Rozeti - 17. Yüzyıl'' yazıyor. Yanındaki gizli cemiyet üye defterinde Graves''in imzası bulunuyor.',
 'clue_bos_kutu.jpeg', 50, 90, 'physical', 1),
(22, 10, 'CROFT-BULGU #08', 'Botanik Toksin Analiz Raporu',
 'Dr. Graves''in deney günlüğü: ''Pasifik adalarına özgü mühürlü kil kaplarda saklanan uçucu bitki özü, havayla temas ettiğinde saniyeler içinde ciğerleri felç eder ve siyanüre benzer tatlı bir badem kokusu bırakır; laboratuvarda sentezlenemez.''',
 'clue_toksin_raporu.jpeg', 70, 58, 'document', 1),

-- Arka Avlu ve Liman Geçidi (room_id = 11)
(23, 11, 'CROFT-BULGU #09', 'Kırık Mühürlü Kil Çömlek ve Pirinç Aparat',
 'Arka avludaki yağmur varilinin arkasına gizlenmiş antik ada çömleği. Mühür kapağı kırılmış; boyun kısmına ise fanustaki yay mekanizmasına tam oturan özel yapım pirinç bir kelepçe lehimlenmiş.',
 'clue_kil_comlek.jpeg', 80, 83, 'physical', 1),
(24, 11, 'CROFT-BULGU #10', 'Liman Bekçisi Gece Tanıklığı',
 'Gece bekçisinin ifadesi: ''Saat 00.05''te Kaptan Blackwood''u arka geçitte heyecanla beklerken gördüm; içeriden biri ona kadife bir kese uzattı ama kapıdan içeri hiç adım atmadı. Beş dakika önce de Lady Beatrice arka bahçeden bavulla sokağa çıktı.''',
 'clue_bekci_tanik.jpeg', 57, 33, 'witness', 0);

-- ── ŞÜPHELİLER (ZOR - CROFT MALİKÂNESİ) ──────────────────────────────────────
INSERT INTO suspects (id, scenario_key, name, description, is_killer, motive, alibi) VALUES
(8, 'hard_vaka', 'Elias Vance',
 'Kriptograf ve Özel Asistan. Antik kilit mekanizmaları ve bulmaca kutuları konusunda eşsiz bir deha; Sir Alistair tüm akademik keşiflerini kendi adıyla tescilletti.',
 1,
 'Akademik geleceğinin Sir Alistair tarafından çalınması ve intikam arzusu.',
 'Saat 22.00''den sonra arşiv odasından hiç çıkmadığını ve cam fanus mekanizmasına aylardır dokunmadığını iddia ediyor.'),
(9, 'hard_vaka', 'Kaptan Julian Blackwood',
 'Eski Gemi Kaptanı ve Kaşif. Yıllar önce Apeiron''un Gözü''nü ilk bulan kişi; Sir Alistair tarafından adada ölüme terk edildi.',
 0,
 'Gasp edilen keşif onuru ve kayıp eseri geri alma hırsı.',
 'Malikâneye aylardır uğramadığını ve adadan getirdiği eski kil çömleğin yıllar önce kaybolduğunu söylüyor.'),
(10, 'hard_vaka', 'Dr. Percival Graves',
 'Özel Doktor ve Kimyager. Sir Alistair''in özel hekimi; yasadışı anatomik deneyleri nedeniyle maktulün şantajına maruz kalıyordu.',
 0,
 'Şantaj belgelerinden kurtulma isteği ve okült cemiyet bağlantıları.',
 'Ouroboros rozetini hiç görmediğini, gizli cemiyetlerle ilgisi olmadığını ve gece revirde uyuduğunu öne sürüyor.'),
(11, 'hard_vaka', 'Lady Beatrice Croft',
 'Maktulün Eşi ve Koleksiyoner. Sahte soyluluk kimliği Sir Alistair tarafından öğrenilmiş, polise ihbar edilmekle tehdit ediliyordu.',
 0,
 'Sahte kimliğinin ifşa olmasını önleme ve özgürlüğünü kazanma çabası.',
 'Kocasıyla hiçbir sorunu olmadığını ve gece yarısına kadar yatak odasından dışarı çıkmadığını söylüyor.');

-- ── İFADELER (ZOR - CROFT MALİKÂNESİ) ────────────────────────────────────────
INSERT INTO statements (id, suspect_id, trigger_type, trigger_clue, content, is_lie) VALUES
-- Elias Vance (suspect_id = 8 - Gerçek Katil)
(13, 8, 'initial', NULL,
 'Sir Alistair''e minnet borçluydum. Gece 22.00''den sonra arşiv odasından tek bir adım dahi atmadım; bodrumdaki cam fanusun kilit veya ağırlık mekanizmasına da aylardır dokunmadım.', 1),
(14, 8, 'after_clue', 18,
 'O çizimler sadece eski bir tapınak bulmacasının teorik eskizleri! Fanusun tabanına tuzak kurduğumu ve 412 gramlık ağırlık dengesini hesapladığımı kanıtlayamazsınız!', 1),

-- Kaptan Julian Blackwood (suspect_id = 9 - Yem / Eser Hırsızı)
(15, 9, 'initial', NULL,
 'Croft Malikânesi''ne aylardır yaklaşmadım. Yıllar önce o lanetli adadan getirdiğim mühürlü kil çömlek de liman deposunda kaybolalı çok oldu.', 1),
(16, 9, 'after_clue', 23,
 'Lanet olsun, evet! Çömleği Elias''a ben verdim ve gece 00.05''te arka kapıda bana ait olan Apeiron''un Gözü''nü teslim aldım! Ama ben kilitli bodruma hiç girmedim, o pirinç yay düzeneğini çömleğe takan da ben değilim; Elias bana sadece uyku buharı olduğunu söylemişti!', 0),

-- Dr. Percival Graves (suspect_id = 10 - Yanıltıcı Şüpheli)
(17, 10, 'initial', NULL,
 'Olay yerindeki o paslı rozeti hayatımda görmedim, gizli okült cemiyetlerle de hiçbir ilgim yoktur. Gece boyunca revirimde tıbbi raporlarımı düzenliyordum.', 1),
(18, 10, 'after_clue', 21,
 'Tamam, rozet benim koleksiyonumdan çalınmış ve cemiyet üyesi olduğumu şantaj korkusuyla gizledim! Ama odayı dolduran o acı badem kokusu benim kimyasallarım değil; günlüklerimde de yazdığı üzere tropik bir bitki özünün gazı, ben o adamı öldürmedim!', 0),

-- Lady Beatrice Croft (suspect_id = 11 - Yanıltıcı Şüpheli)
(19, 11, 'initial', NULL,
 'Kocamla aramızda en ufak bir anlaşmazlık yoktu. Gece yarısına kadar üst kattaki yatak odamda uyuyordum, malikâneden ayrılmaya da hiç niyetim yoktu.', 1),
(20, 11, 'after_clue', 20,
 'Evet, sahte pasaportla gece yarısı Fransa vapuruna yetişmek için arka bahçeden kaçıyordum; beni bekçi de gördü! Ama bodrumdaki kilitli odaya hiç inmedim, kocamın ölümüyle hiçbir ilgim yok!', 0);

-- ── ÇELİŞKİLER (ZOR - CROFT MALİKÂNESİ) ──────────────────────────────────────
INSERT INTO contradictions (statement_id, clue_id, explanation) VALUES
(13, 18, 'Elias''ın defterindeki yaylı kapan taslağı ve ''412 gram'' hesabı, fanus mekanizmasına dokunmadığı ve arşivden çıkmadığı ifadesini çürütüyor.'),
(14, 23, 'Kil çömleğin boynundaki özel pirinç kelepçe, fanus tabanındaki yay yuvasıyla birebir uyuşuyor; Elias''ın tuzak kurmadığı iddiası tamamen çöktü.'),
(15, 23, 'Arka avluda bulunan kırık mühürlü kil çömlek, Kaptan Blackwood''un malikâneye gelmediği ve çömleğin kaybolduğu sözünü yalanlıyor.'),
(17, 21, 'Revir vitrinindeki boş rozet kutusu ve imzalı cemiyet defteri, Dr. Graves''in rozeti tanımadığı ve cemiyetlerle ilgisi olmadığı ifadesini çürütüyor.'),
(19, 20, 'Arşivdeki sahte Fransız pasaportu ve 00.30 vapur bileti notu, Lady Beatrice''in gece boyunca uyuduğu ve kaçış planı yapmadığı sözünü yalanlıyor.');