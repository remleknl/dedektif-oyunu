PRAGMA foreign_keys = ON;

-- ── SENARYOLAR (KOLAY / ORTA / ZOR) ──────────────────────────────────────────
INSERT INTO scenarios (slug, level, title, summary, cover_image, is_ready) VALUES
('easy_karaca', 'KOLAY',
 'Karaca Malikânesi''ndeki Son Tablo',
 'Fırtına gecesi Selim Karaca çalışma odasında zehirlenmiş halde bulunur; kasadaki değerli broş kayıptır.',
 'room_calisma.jpg', 1),
('medium_vaka', 'ORTA',
 'Orta Seviye Vaka (Hazırlanıyor)',
 'Yeni hikaye, odalar ve deliller eklenecek.',
 'room_orta.jpg', 0),
('hard_vaka', 'ZOR',
 'Zor Seviye Vaka (Hazırlanıyor)',
 'Yeni hikaye, odalar ve deliller eklenecek.',
 'room_zor.jpg', 0);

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
 'Ağır çelik gömme kasanın kapağı açık. Mandallarda hiçbir zorlama veya levye izi yok; şifre doğru çevrilerek içeriden açılmış. İç kısımdaki zümrüt broşun kadife yuvası boş.',
 'clue_kasa.jpg', 45, 70, 'physical', 1),
(3, 1, 'VAKA-BULGU #03', 'Yırtılmış Mektup Parçası',
 'Masanın kenarındaki aceleyle yırtılmış kâğıt parçasında Selim Karaca''nın el yazısıyla şu ifade net bir şekilde okunuyor: ''...bunu kimse öğrenmemeli, özellikle kızım...''',
 'clue_mektup.jpg', 85, 60, 'document', 1),

-- Mutfak
(4, 2, 'VAKA-BULGU #04', 'Temizlik Bezi & İlaç Şişesi',
 'Kiler dolabının arka köşesine tıkılmış koyu renkli cam şişe. Solmuş etiketinde kurukafa amblemi ve ''Zirai Böcek Zehri'' ibaresi zorlukla seçiliyor. İçi tamamen boşaltılmış.',
 'clue_zehir.jpg', 85, 60, 'physical', 1),
(5, 2, 'VAKA-BULGU #05', 'Saat Çizelgesi',
 'Mutfak panosuna iğnelenmiş servis kâğıdında belirgin bir kayıt var: ''23.00 - Çalışma odasına beyefendi için taze kahve servisi.''',
 'clue_cizelge.jpg', 40, 77, 'document', 1),

-- Kütüphane
(6, 3, 'VAKA-BULGU #06', 'Islak Palto & Çamurlu Ayakkabı İzi',
 'Balkon kapısı hafifçe aralık duruyor. Eşikten içeriye doğru 43 numara kaba dişli çamurlu iş botu izleri uzanıyor. Yanındaki askılıkta duran palto hâlâ sırılsıklam.',
 'clue_bot.jpg', 63, 40, 'physical', 1);

-- ── ŞÜPHELİLER (KOLAY - KARACA MALİKÂNESİ) ──────────────────────────────────
INSERT INTO suspects (id, scenario_key, name, description, is_killer, motive, alibi) VALUES
(1, 'easy_karaca', 'Banu Tekin',
 'Malikânede gece servis ve mutfak işlerinden sorumlu personel.',
 1,
 'Kahve servisi ve zehir erişimiyle bağlantılı durum.',
 'Gece kahve servisi yapmadığını öne sürüyor.'),
(2, 'easy_karaca', 'Aylin Karaca',
 'Selim Karaca''nın kızı.',
 0,
 'Miras ve vasiyetname ile ilgili durum.',
 'Kasa şifresi ve mektup taslağıyla ilgili sorgulanabilir.'),
(3, 'easy_karaca', 'Murat Çelik',
 'Malikânenin şoförü.',
 0,
 'Gece geç saatteki hareketleri.',
 'Binaya gece yarısına kadar girmediğini söylüyor.');

-- ── İFADELER ──────────────────────────────────────────────────────────────────
INSERT INTO statements (id, suspect_id, trigger_type, trigger_clue, content, is_lie) VALUES
(1, 1, 'initial', NULL,
 'Gece boyunca mutfakta işlerimle ilgilendim, çalışma odasına kahve götürmedim.', 1),
(2, 1, 'after_clue', 5,
 'Çizelgede 23.00 yazıyor olabilir ama o saatte kahve servisi yapmadım.', 1),
(3, 2, 'initial', NULL,
 'Babamın vasiyetinde veya kasasında gizli bir şey yoktu.', 0),
(4, 3, 'initial', NULL,
 'Hava kötüydü ama gece yarısına kadar binaya girmedim.', 1);

-- ── ÇELİŞKİLER ────────────────────────────────────────────────────────────────
INSERT INTO contradictions (statement_id, clue_id, explanation) VALUES
(1, 5, 'Saat çizelgesinde 23.00''te çalışma odasına kahve servisi kaydı bulunuyor.'),
(2, 4, 'Kilerdeki boş zehir şişesi ve fincandaki bulgular mutfak/servis bağlantısını güçlendiriyor.'),
(4, 6, 'Kütüphanedeki balkon eşiğinde 43 numara çamurlu bot izi ve ıslak palto bulunuyor.');