"""Interface text. Both languages must have the same keys."""

ID = {
    # ── Umum ──
    "close": "Tutup",
    "cancel": "Batal",
    "save": "Simpan",
    "remove": "Hapus",
    "clear_all": "Kosongkan",
    "reset": "Reset",
    "save_as": "Simpan sebagai…",
    "file_saved": "Tersimpan: {path}",
    "save_failed": "File tidak bisa disimpan: {error}",
    "default_value": "Bawaan",
    "result_label": "Hasil",
    "and_more": "… dan {n} lainnya",
    "open_settings": "Buka Pengaturan",
    "toolbar_tip": "Routing Plan: hitung rute dari titik-titik Anda",

    # ── Sumber rute ──
    "tip_name": "Penjelasan: {name}",
    "engine_label": "Sumber rute",
    "engine_nusaroad": "NusaRoad",
    "engine_valhalla": "Server Valhalla",
    "engine_osrm": "OSRM",
    "demo_route": "Mode demo tanpa API key: sampai 10 titik dan 20 permintaan per jam.",
    "demo_isochrone": (
        "Mode demo tanpa API key: 30 menit atau 15 km, 2 kontur, dan 20 permintaan per jam."
    ),
    "demo_matrix": "Mode demo tanpa API key: sampai 5 × 5 titik dan 20 permintaan per jam.",
    "demo_match": (
        "Di NusaRoad, map matching hanya tersedia di paket Custom API, dengan API key."
    ),
    "enter_key": "Isi API key",
    "hint_route_nusaroad": "Jaringan jalan Indonesia, memakai kuota API key Anda.",
    "hint_route_valhalla": (
        "Jaringan jalan seluruh dunia. Alamat bawaannya adalah server publik "
        "Valhalla dari FOSSGIS, hanya untuk pemakaian ringan."
    ),
    "hint_route_osrm": (
        "Jaringan jalan seluruh dunia. Alamat bawaannya adalah server demo publik "
        "OSRM, hanya untuk pemakaian ringan."
    ),
    "hint_isochrone_nusaroad": "Batas paket Free: 30 menit atau 15 km, dan 2 kontur.",
    "hint_matrix_nusaroad": (
        "Batas paket Free: 100 pasangan asal dan tujuan per permintaan, "
        "misalnya 10 × 10."
    ),
    "hint_match_nusaroad": "Di NusaRoad, map matching hanya tersedia di paket Custom API.",
    "demo_fleet": (
        "Rute armada memerlukan API key. Akun Free tidak berbayar, dan cukup untuk "
        "20 lokasi dan 5 kendaraan."
    ),
    "hint_fleet_nusaroad": "Batas paket Free: 20 lokasi berbeda dan 5 kendaraan.",
    "data_source_label": "Sumber data",
    "demo_geocode": "Mode demo tanpa API key: 20 permintaan per jam. Hanya alamat di Indonesia.",
    "hint_geocode_nusaroad": (
        "Hanya alamat di Indonesia. Tiap pencarian memakai 1 unit kuota API key Anda."
    ),
    "demo_nearby": "Mode demo tanpa API key: sampai 20 tempat dan 20 permintaan per jam.",
    "hint_nearby_nusaroad": (
        "Hanya tempat di Indonesia. Tiap pencarian memakai 1 unit kuota API key Anda."
    ),
    "demo_geocode_table": (
        "Geocode tabel memerlukan API key. Akun Free tidak berbayar, dan cukup untuk "
        "100 alamat per hari."
    ),
    "hint_geocode_table_nusaroad": "Hanya alamat di Indonesia.",

    # ── Mencari alamat ──
    "address_title": "Cari Alamat",
    "address_text": "Alamat atau tempat",
    "address_placeholder": "Jl. Asia Afrika 65, Bandung",
    "address_search": "Cari",
    "address_hint": "Tekan Enter untuk mencari. Tulis juga nama kotanya.",
    "address_drag": (
        "Hasil bisa meleset dari lokasi sebenarnya. Kalau perlu, geser lingkaran merah di "
        "peta ke tempat yang benar."
    ),
    "address_use": "Pakai titik ini",
    "address_add": "Tambah titik",
    "address_credit": "Data alamat © kontributor {osm} dan {overture}.",
    "address_too_short": "Tulis minimal 3 huruf.",
    "address_loading": "Mencari alamat…",
    "address_none": "Alamat tidak ditemukan. Coba tulis nama jalan dan kotanya saja.",
    "address_low": "Tingkat keyakinan hasil ini rendah. Periksa titiknya di peta sebelum dipakai.",
    "address_check": "Periksa titiknya di peta. Geser kalau belum tepat.",
    "address_moved": "Titik digeser. Posisi yang baru akan dipakai.",
    "address_choose": "Cari alamat dulu, lalu pilih salah satu hasilnya.",
    "address_added": "Titik ditambahkan: {name}. Cari alamat lain, atau tutup jendela ini.",
    "confidence_high": "Keyakinan tinggi",
    "confidence_medium": "Keyakinan sedang",
    "confidence_low": "Keyakinan rendah",
    "match_kind_address": "nomor rumah",
    "match_kind_street": "nama jalan",
    "match_kind_place": "nama tempat",
    "match_kind_area": "wilayah",
    "add_from_address": "Cari alamat",
    "fill_names": "Isi alamat",
    "fill_names_tip": "Cari alamat untuk titik yang belum punya nama",
    "names_none": "Semua titik sudah punya nama, atau daftarnya masih kosong.",
    "names_many": "{n} titik belum punya nama. Tiap titik memakai 1 permintaan. Lanjutkan?",
    "names_some": "{n} dari {total} titik mendapat alamat. Sisanya tidak punya alamat di dekatnya.",
    "names_done": "{n} titik mendapat alamat.",
    "queue_progress": "Mencari alamat: {done} dari {total}.",
    "queue_waiting": (
        "Mencari alamat: {done} dari {total}. Batas per menit tercapai, lanjut dalam "
        "{seconds} detik."
    ),
    "queue_stop": "Berhenti",

    # ── Tempat sekitar ──
    "nearby_title": "Tempat Sekitar",
    "nearby_centre": "Pusat pencarian",
    "nearby_what": "Yang dicari",
    "nearby_by_category": "Jenis tempat",
    "nearby_by_text": "Nama tempat",
    "nearby_text_placeholder": "Contoh: Indomaret",
    "nearby_radius": "Radius",
    "nearby_limit": "Jumlah maksimal",
    "nearby_hint": (
        "Pilih satu baris untuk melihat tempatnya di peta. Untuk memakai semuanya di jendela "
        "rute, pilih “Dari layer”, lalu Nearby places."
    ),
    "nearby_compute": "Cari tempat",
    "nearby_loading": "Mencari tempat…",
    "nearby_none": "Tidak ada tempat yang cocok. Coba perbesar radiusnya.",
    "nearby_item": "{rank}. {name} ({distance} m)",
    "nearby_done": "{n} tempat ditambahkan ke peta. Jaraknya diukur lurus, bukan lewat jalan.",
    "category_minimarket": "Minimarket",
    "category_supermarket": "Supermarket",
    "category_market": "Pasar",
    "category_mall": "Mal",
    "category_laundry": "Laundry",
    "category_restaurant": "Restoran",
    "category_cafe": "Kafe",
    "category_kos": "Kos",
    "category_hotel": "Hotel",
    "category_school": "Sekolah",
    "category_university": "Kampus",
    "category_hospital": "Rumah sakit",
    "category_clinic": "Klinik",
    "category_pharmacy": "Apotek",
    "category_bank": "Bank",
    "category_atm": "ATM",
    "category_mosque": "Masjid",
    "category_church": "Gereja",
    "category_fuel": "SPBU",
    "category_parking": "Parkir",
    "category_bus_stop": "Halte",
    "category_station": "Stasiun",
    "category_police": "Kantor polisi",
    "category_park": "Taman",

    # ── Geocode tabel ──
    "table_title": "Geocode Tabel",
    "table_source": "Tabel",
    "table_columns": "Kolom alamat",
    "table_suffix": "Tambahan di akhir",
    "table_suffix_placeholder": "Bandung, Jawa Barat",
    "table_example": "Yang dikirim untuk baris pertama: {address}",
    "table_rows": "Baris",
    "table_start": "Mulai dari baris",
    "table_count": "Jumlah baris",
    "table_quota_hint": (
        "Tiap alamat memakai 1 unit kuota. Paket Free memuat 100 unit per hari dan 10 "
        "permintaan per menit, jadi 100 alamat perlu sekitar 10 menit."
    ),
    "table_file_filter": "Tabel (*.csv *.xlsx)",
    "table_file_failed": "File ini tidak bisa dibaca sebagai tabel.",
    "table_compute": "Cari alamat",
    "table_no_source": "Pilih file CSV atau XLSX, atau tambahkan tabel ke proyek.",
    "table_no_columns": "Nyalakan minimal satu kolom alamat.",
    "table_no_addresses": "Tidak ada alamat di baris yang dipilih.",
    "table_layer": "Alamat: {name}",
    "table_done": (
        "{found} dari {rows} baris mendapat titik, {low} di antaranya dengan keyakinan rendah. "
        "Titiknya bisa digeser dengan Vertex Tool di QGIS. Layer ini sementara, jadi simpan "
        "ke file."
    ),
    "table_continue": "Berhenti sebelum baris {row}. Jalankan lagi untuk melanjutkan dari sana.",

    # ── Kendaraan ──
    "vehicle_label": "Kendaraan",
    "mode_car": "Mobil",
    "mode_auto": "Mobil",
    "mode_motorcycle": "Motor",
    "mode_motor-scooter": "Skuter",
    "mode_motor_scooter": "Skuter",
    "mode_taxi": "Taksi",
    "mode_van": "Van",
    "mode_light-truck-4t": "Truk engkel 4 ton",
    "mode_truck": "Truk",
    "mode_bus": "Bus",
    "mode_bicycle": "Sepeda",
    "mode_bike": "Sepeda",
    "mode_pedestrian": "Jalan kaki",
    "mode_foot": "Jalan kaki",
    "size_van": "Ukuran tetap: tinggi 2,3 m, lebar 1,9 m, panjang 5,5 m, berat 3,5 t.",
    "size_light-truck-4t": "Ukuran tetap: tinggi 3,2 m, lebar 2,2 m, panjang 7 m, berat 8 t.",
    "vehicle_size": "Ukuran truk",
    "height": "Tinggi",
    "width": "Lebar",
    "length": "Panjang",
    "weight": "Berat",
    "speed": "Kecepatan",
    "bike_label": "Sepeda",
    "bike_road": "Balap",
    "bike_hybrid": "Hybrid",
    "bike_cross": "Cross",
    "bike_mountain": "Gunung",
    "walk_label": "Jalan kaki",
    "preference_label": "Preferensi jalan",
    "shortest": "Pilih jarak terpendek, bukan waktu tercepat",
    "use_living_streets": "Jalan permukiman",
    "use_tracks": "Jalan tanah atau kebun",
    "preference_hint": "0 berarti dihindari, 1 berarti diutamakan.",

    # ── Jendela rute ──
    "route_title": "Hitung Rute",
    "route_compute": "Hitung rute",
    "need_two_points": "Tambahkan minimal 2 titik",
    "tab_points": "Titik",
    "tab_vehicle": "Kendaraan",
    "tab_options": "Opsi",
    "points_label": "Titik rute",
    "add_from_map": "Klik di peta",
    "add_from_file": "Dari file",
    "add_from_layer": "Dari layer",
    "col_name": "Nama",
    "col_lat": "Lat",
    "col_lon": "Lon",
    "point_count": "{n} titik",
    "unnamed_point": "Tanpa nama",
    "move_up": "Pindah ke atas",
    "move_down": "Pindah ke bawah",
    "load_points": "Muat titik",
    "layer_label": "Layer:",
    "points_file_filter": "File titik (*.csv *.xlsx *.geojson *.json *.kml)",
    "load_failed": "Titik tidak bisa dimuat: {error}",
    "no_vector_layer": "Tidak ada layer yang cocok di proyek ini.",
    "invalid_points": "Koordinat di baris {rows} tidak valid.",
    "order_label": "Urutan",
    "start_from": "Mulai dari",
    "end_at": "Berakhir di",
    "roundtrip": "Kembali ke titik awal",
    "optimize_order": "Cari urutan singgah tercepat",
    "optimize_nusaroad": "Di NusaRoad, fitur ini hanya tersedia di paket Custom API.",
    "start_equals_end": (
        "Titik awal dan akhir sama. Pilih titik lain, atau nyalakan "
        "“Kembali ke titik awal”."
    ),
    "avoid_label": "Hindari",
    "avoid_motorway": "Jalan tol dan jalan bebas hambatan",
    "avoid_toll": "Jalan berbayar",
    "avoid_ferry": "Feri",
    "avoid_track": "Jalan tanah atau kebun",
    "avoid_living_street": "Jalan permukiman",
    "time_label": "Waktu",
    "time_now": "Sekarang",
    "time_depart": "Berangkat pada",
    "time_arrive": "Tiba pada",
    "plate_label": "Digit terakhir pelat",
    "plate_off": "Abaikan",
    "plate_odd": "Ganjil",
    "plate_even": "Genap",
    "plate_hint": (
        "Untuk aturan ganjil genap di Jakarta, pada tanggal dan jam berangkat. "
        "Nomor pelat lengkap tidak diperlukan."
    ),
    "rules_on": "Hasil ini tidak memakai jalan ganjil genap yang tertutup untuk pelat Anda.",
    "rules_left": (
        "Aturan ganjil genap berlaku untuk pelat Anda. {distance} dari rute ini tetap lewat "
        "jalan tersebut, karena tidak ada jalan lain."
    ),
    "rules_off": "Pada jam berangkat ini, aturan ganjil genap tidak berlaku untuk pelat Anda.",
    "tolls_label": "Tarif tol",
    "tolls_add": "Hitung tarif tol",
    "tolls_hint": "Totalnya muncul di panel petunjuk arah, dengan rincian per ruas.",
    "toll_class_label": "Golongan truk",
    "toll_class_auto": "Otomatis",
    "toll_class_hint": "Otomatis memakai berat truk. Tanpa ukuran sendiri, golongannya V.",
    "toll_title": "Tarif tol",
    "toll_class": "Golongan {name}",
    "toll_none": "Tidak lewat jalan tol",
    "toll_unknown": "Tarif belum diketahui",
    "toll_at_least": "Minimal {total}",
    "toll_partial": "Total belum lengkap. Tarif ruas ini belum ada di data NusaRoad: {names}.",
    "toll_press": (
        "Sebagian tarif diambil dari berita kenaikan tarif, belum dari tabel resmi BPJT."
    ),
    "outside_title": "Titik di luar Indonesia",
    "outside_body": (
        "NusaRoad hanya mencakup Indonesia. Titik ini ada di luar:\n\n{points}\n\n"
        "Tetap kirim?"
    ),
    "reset_tip": "Kosongkan titik dan kembalikan semua pilihan",
    "preset": "Preset",
    "preset_save": "Simpan preset…",
    "preset_load": "Buka preset…",
    "preset_saved": "Preset tersimpan: {path}",
    "preset_loaded": "Preset dibuka: {path}",
    "preset_failed": "Preset gagal: {error}",
    "tip_link": "☕ Traktir kopi",

    # ── Memilih titik di peta ──
    "pick_on_map": "Pilih di peta",
    "pick_hint": "Klik satu titik di peta. Jendela Routing Plan muncul lagi setelahnya.",

    # ── Proses dan kesalahan ──
    "calculating_route": "Menghitung rute…",
    "route_cancelled": "Perhitungan rute dibatalkan",
    "route_failed": "Gagal menghitung rute",
    "render_failed": "Rute tidak bisa digambar: {error}",
    "no_route_title": "Rute tidak ditemukan",
    "no_route_message": (
        "Tidak ada rute yang menghubungkan titik-titik ini.\n\n"
        "Yang bisa dicoba:\n"
        "1. Geser titik lebih dekat ke jalan utama\n"
        "2. Ganti jenis kendaraan\n"
        "3. Pastikan semua titik terhubung jalan, bukan di laut, hutan, atau "
        "pulau tanpa jembatan dan feri\n\n"
        "Pesan server:\n{detail}"
    ),
    "error_no_route": "Rute tidak ditemukan. Geser titik lebih dekat ke jalan. ({detail})",
    "out_of_coverage": "Ada titik di luar jangkauan data jalan. {detail}",
    "error_with_code": "{message} (kode {code})",
    "error_network": "Server tidak bisa dihubungi. Periksa koneksi internet. ({detail})",
    "error_demo_limit": (
        "Permintaan melebihi batas mode demo. Kurangi titik, waktu, jarak, atau kontur, "
        "atau pakai API key sendiri. Akun Free tidak berbayar."
    ),
    "error_demo_quota": (
        "Jatah mode demo sudah habis untuk saat ini. Coba lagi nanti, atau pakai API key "
        "sendiri. Akun Free tidak berbayar."
    ),
    "error_demo_feature": (
        "Mode demo tidak punya fitur ini. Map matching dan urutan tercepat memerlukan "
        "API key dengan paket Custom API."
    ),
    "error_demo_unavailable": (
        "Mode demo NusaRoad sedang tidak tersedia. Pakai API key sendiri. Akun Free "
        "tidak berbayar."
    ),
    "error_auth": "API key NusaRoad salah atau sudah dicabut.",
    "error_auth_browser_key": (
        "API key ini hanya berlaku untuk situs web tertentu. Untuk QGIS, buat key "
        "dengan “Domain diizinkan” kosong."
    ),
    "error_plan": (
        "Paket API key Anda tidak mencakup fitur ini. Map matching dan urutan "
        "tercepat memerlukan paket Custom API."
    ),
    "error_too_large": (
        "Permintaan melebihi batas paket Anda. Kurangi titik, waktu, jarak, atau kontur."
    ),
    "error_rate_limited": "Terlalu banyak permintaan. Coba lagi dalam {seconds} detik.",
    "error_quota": "Kuota API key Anda sudah habis untuk periode ini.",
    "error_unavailable": "Server sedang tidak tersedia. Coba lagi beberapa menit lagi.",
    "error_unsupported": "Sumber rute ini tidak punya fitur tersebut.",
    "error_needs_key": (
        "Fitur ini memerlukan API key NusaRoad. Akun Free tidak berbayar."
    ),
    "error_fleet_too_large": (
        "Terlalu banyak lokasi atau kendaraan untuk paket Anda. Paket Free memuat "
        "20 lokasi berbeda, termasuk depot, dan 5 kendaraan."
    ),

    # ── Isochrone ──
    "iso_title": "Isochrone",
    "iso_origin": "Titik awal",
    "iso_contours_label": "Kontur",
    "iso_metric_time": "Waktu",
    "iso_metric_distance": "Jarak",
    "iso_add_contour": "Tambah kontur",
    "iso_remove_contour": "Hapus terakhir",
    "minutes_suffix": " menit",
    "iso_shape_label": "Bentuk area",
    "iso_denoise": "Buang area kecil",
    "iso_generalize": "Sederhanakan garis",
    "iso_shape_hint": "Nilai 1 hanya menyisakan area terbesar. Nilai 0 menyimpan semuanya.",
    "iso_compute": "Hitung isochrone",
    "iso_loading": "Menghitung isochrone…",
    "iso_done": "Isochrone ditambahkan ke peta.",
    "iso_layer_name": "Isochrones",

    # ── OD Matrix ──
    "matrix_title": "OD Matrix",
    "matrix_sources": "Titik asal",
    "matrix_targets": "Titik tujuan",
    "matrix_export_csv": "Ekspor CSV",
    "matrix_draw_lines": "Gambar garis penghubung di peta",
    "matrix_compute": "Hitung matrix",
    "matrix_loading": "Menghitung matrix…",
    "matrix_done": "{n} pasangan dihitung. Tabelnya ada di panel Layers.",
    "matrix_no_sources": "Tambahkan minimal satu titik asal.",
    "matrix_no_targets": "Tambahkan minimal satu titik tujuan.",

    # ── Armada ──
    "fleet_title": "Rute Armada",
    "fleet_depot": "Depot",
    "fleet_return": "Kembali ke depot",
    "fleet_stops": "Tujuan",
    "fleet_vehicles": "Kendaraan",
    "fleet_vehicles_hint": (
        "Pelat dipakai untuk aturan ganjil genap di Jakarta, hanya untuk mobil, van, dan truk."
    ),
    "fleet_add_vehicle": "Tambah kendaraan",
    "fleet_capacity_prefix": "Maks. tujuan: ",
    "fleet_plate": "Pelat: {plate}",
    "fleet_service": "Lama di tiap tujuan",
    "fleet_compute": "Bagi rute",
    "fleet_loading": "Membagi tujuan ke kendaraan…",
    "fleet_no_stops": "Tambahkan minimal satu tujuan.",
    "fleet_done": (
        "{stops} tujuan untuk {vehicles} kendaraan: {distance}, {duration} di jalan. "
        "Urutan dan jam tiba ada di layer Fleet stops."
    ),
    "fleet_tolls": "Tarif tol: {total}.",
    "fleet_idle": "Tidak dipakai: kendaraan {numbers}.",
    "fleet_left": (
        "{n} tujuan tidak kebagian kendaraan. Tambah kendaraan, atau naikkan batas tujuannya."
    ),
    "fleet_unreachable": "Tidak ada jalan ke tujuan di baris {rows}. Coba geser titiknya.",

    # ── Map matching ──
    "match_title": "Map Matching",
    "match_source_label": "Jejak GPS",
    "match_shape_match": "Cara mencocokkan",
    "match_walk_or_snap": "Otomatis",
    "match_map_snap": "Tempel ke jalan",
    "match_edge_walk": "Ikuti persis",
    "match_shape_hint": (
        "Pakai “Ikuti persis” hanya untuk jejak yang berasal dari hasil rute."
    ),
    "match_compute": "Cocokkan jejak",
    "match_with_attributes": "Ambil atribut ruas jalan",
    "match_confidence": "Jejak dicocokkan. Tingkat keyakinan {conf}%.",
    "match_done": "Jejak dicocokkan.",
    "match_loading": "Mencocokkan jejak ke jalan…",

    # ── Sumber garis ──
    "trace_route": "Rute terakhir",
    "trace_layer": "Layer",
    "trace_file": "File",
    "trace_polyline": "Polyline",
    "trace_empty": "Data garis memerlukan minimal 2 titik.",
    "trace_no_route": "Belum ada rute. Hitung rute dulu.",
    "choose_file": "Pilih file…",
    "polyline_placeholder": "Tempel encoded polyline (presisi 6)",
    "polyline_invalid": "Polyline tidak bisa dibaca. Gunakan presisi 6.",

    # ── Expansion ──
    "exp_title": "Expansion (Debug)",
    "exp_action": "Jenis pencarian",
    "exp_action_route": "Rute",
    "exp_action_isochrone": "Isochrone 15 menit",
    "exp_action_sources_to_targets": "Matrix",
    "exp_destination": "Titik tujuan",
    "exp_skip_opposites": "Lewati arah sebaliknya",
    "exp_properties_label": "Atribut",
    "exp_compute": "Hitung expansion",
    "exp_loading": "Menghitung expansion…",
    "exp_done": "Expansion ditambahkan ke peta.",

    # ── Elevasi ──
    "elev_title": "Profil Elevasi",
    "elev_source_label": "Garis",
    "elev_resample": "Jarak antar sampel",
    "elev_no_resample": "Setiap titik garis",
    "elev_compute": "Hitung elevasi",
    "elev_export_csv": "Ekspor CSV",
    "elev_loading": "Menghitung elevasi…",
    "elev_done": "Elevasi dihitung. Tabelnya ada di panel Layers.",

    # ── Snap to Road ──
    "locate_title": "Snap to Road",
    "locate_input_label": "Titik",
    "locate_count": "Jumlah hasil",
    "col_distance": "Jarak",
    "col_road_class": "Kelas jalan",
    "locate_compute": "Cari jalan",
    "locate_no_results": "Tidak ada jalan di dekat titik ini.",
    "locate_done": "{n} jalan ditemukan.",
    "locate_loading": "Mencari jalan terdekat…",

    # ── Panel petunjuk arah ──
    "directions": "Petunjuk Arah",
    "route_summary": "{points} titik · {legs} segmen",
    "export_label": "Ekspor",
    "export_html_tip": "Halaman HTML dengan peta interaktif",
    "export_geojson_tip": "Rute dan manuver sebagai GeoJSON",
    "export_kml_tip": "Rute dan manuver sebagai KML",
    "export_gpkg_tip": "Layer rute dan manuver sebagai GeoPackage",
    "archive": "Arsipkan",
    "archive_tip": "Simpan rute ini di grup layer sendiri, supaya tidak diganti rute berikutnya",
    "archive_name": "Nama grup:",
    "archive_empty": "Belum ada rute untuk diarsipkan.",
    "archive_done": "Rute diarsipkan sebagai “{name}”.",
    "clear_route": "Hapus rute",
    "clear_route_tip": "Hapus rute ini dari peta dan tutup panel",
    "html_saved": "HTML tersimpan: {path}",
    "geojson_saved": "GeoJSON tersimpan: {path}",
    "kml_saved": "KML tersimpan: {path}",
    "gpkg_saved": "GeoPackage tersimpan: {path}",
    "export_html_failed": "Gagal ekspor HTML: {error}",
    "export_geojson_failed": "Gagal ekspor GeoJSON: {error}",
    "export_kml_failed": "Gagal ekspor KML: {error}",
    "export_gpkg_failed": "Gagal ekspor GPKG: {error}",
    "layer_not_available": "Layer rute tidak tersedia untuk ekspor",
    "html_filter": "HTML (*.html)",
    "geojson_filter": "GeoJSON (*.geojson)",
    "kml_filter": "KML (*.kml)",
    "gpkg_filter": "GeoPackage (*.gpkg)",

    # ── Pengaturan ──
    "settings_menu": "Pengaturan",
    "settings_title": "Pengaturan Routing Plan",
    "settings_saved": "Pengaturan disimpan",
    "key_label": "API key NusaRoad",
    "key_hint": (
        "Tanpa key, NusaRoad berjalan dalam mode demo dengan batas kecil. Saat membuat "
        "key, kosongkan “Domain diizinkan”. QGIS menyimpan key terenkripsi, dan bisa "
        "meminta master password Anda."
    ),
    "key_create": "Buat key di {link}.",
    "key_link": "halaman API key",
    "key_stored": "Key sudah tersimpan. Isi untuk menggantinya.",
    "key_remove": "Hapus key",
    "key_not_saved": (
        "API key tidak tersimpan karena penyimpanan autentikasi QGIS terkunci. "
        "Isi master password QGIS, lalu coba lagi."
    ),
    "valhalla_url": "Alamat server Valhalla",
    "valhalla_hint": (
        "Kosongkan untuk memakai server publik Valhalla dari FOSSGIS, hanya untuk "
        "pemakaian ringan. Anda juga bisa mengisi alamat server sendiri."
    ),
    "osrm_url": "Alamat server OSRM",
    "osrm_hint": "Kosongkan untuk memakai server demo publik OSRM.",
    "language": "Bahasa petunjuk arah",
    "units": "Satuan jarak",
    "units_km": "Kilometer",
    "units_miles": "Mil",
    "timeout": "Batas waktu permintaan",
    "seconds_suffix": " detik",
    "auto_clear_previous": "Ganti hasil sebelumnya saat menghitung lagi",
    "privacy_notice": (
        "Koordinat titik Anda dikirim ke sumber rute yang dipilih. Alamat dan nama tempat "
        "yang Anda cari dikirim ke NusaRoad."
    ),
    "data_notice": "Data jalan © kontributor {osm}. {fix}",
    "fix_the_map": "Laporkan kesalahan peta",
    "reset_default": "Kembalikan bawaan",
}

EN = {
    # ── General ──
    "close": "Close",
    "cancel": "Cancel",
    "save": "Save",
    "remove": "Remove",
    "clear_all": "Clear",
    "reset": "Reset",
    "save_as": "Save as…",
    "file_saved": "Saved: {path}",
    "save_failed": "Could not save the file: {error}",
    "default_value": "Default",
    "result_label": "Result",
    "and_more": "… and {n} more",
    "open_settings": "Open Settings",
    "toolbar_tip": "Routing Plan: compute a route from your points",

    # ── Route source ──
    "tip_name": "Explanation: {name}",
    "engine_label": "Route source",
    "engine_nusaroad": "NusaRoad",
    "engine_valhalla": "Valhalla server",
    "engine_osrm": "OSRM",
    "demo_route": "Demo mode without an API key: up to 10 points and 20 requests per hour.",
    "demo_isochrone": (
        "Demo mode without an API key: 30 minutes or 15 km, 2 contours, and 20 requests "
        "per hour."
    ),
    "demo_matrix": (
        "Demo mode without an API key: up to 5 × 5 points and 20 requests per hour."
    ),
    "demo_match": (
        "On NusaRoad, map matching is only in the Custom API plan, with an API key."
    ),
    "enter_key": "Enter an API key",
    "hint_route_nusaroad": "Roads in Indonesia. Uses the quota of your API key.",
    "hint_route_valhalla": (
        "Roads of the whole world. The default address is the public Valhalla "
        "server of FOSSGIS, for light use only."
    ),
    "hint_route_osrm": (
        "Roads of the whole world. The default address is the public OSRM demo "
        "server, for light use only."
    ),
    "hint_isochrone_nusaroad": "Free plan limits: 30 minutes or 15 km, and 2 contours.",
    "hint_matrix_nusaroad": (
        "Free plan limit: 100 origin and destination pairs per request, "
        "for example 10 × 10."
    ),
    "hint_match_nusaroad": "On NusaRoad, map matching is only in the Custom API plan.",
    "demo_fleet": (
        "Fleet routes need an API key. A Free account costs nothing, and is enough for "
        "20 locations and 5 vehicles."
    ),
    "hint_fleet_nusaroad": "Free plan limits: 20 different locations and 5 vehicles.",
    "data_source_label": "Data source",
    "demo_geocode": (
        "Demo mode without an API key: 20 requests per hour. Addresses in Indonesia only."
    ),
    "hint_geocode_nusaroad": (
        "Addresses in Indonesia only. Each search uses 1 unit of the quota of your API key."
    ),
    "demo_nearby": "Demo mode without an API key: up to 20 places and 20 requests per hour.",
    "hint_nearby_nusaroad": (
        "Places in Indonesia only. Each search uses 1 unit of the quota of your API key."
    ),
    "demo_geocode_table": (
        "Tables need an API key. A Free account costs nothing, and is enough for 100 "
        "addresses per day."
    ),
    "hint_geocode_table_nusaroad": "Addresses in Indonesia only.",

    # ── Address search ──
    "address_title": "Find Address",
    "address_text": "Address or place",
    "address_placeholder": "Jl. Asia Afrika 65, Bandung",
    "address_search": "Search",
    "address_hint": "Press Enter to search. Include the name of the city.",
    "address_drag": (
        "A result can be away from the real location. If necessary, drag the red circle on "
        "the map to the correct place."
    ),
    "address_use": "Use this point",
    "address_add": "Add point",
    "address_credit": "Address data © {osm} contributors and {overture}.",
    "address_too_short": "Type at least 3 letters.",
    "address_loading": "Searching…",
    "address_none": "Address not found. Try only the name of the street and the city.",
    "address_low": "The confidence of this result is low. Check the point on the map before you use it.",
    "address_check": "Check the point on the map. Drag it if it is not correct.",
    "address_moved": "You moved the point. The new position will be used.",
    "address_choose": "Search for an address first, then select one of the results.",
    "address_added": "Point added: {name}. Search for another address, or close this window.",
    "confidence_high": "High confidence",
    "confidence_medium": "Medium confidence",
    "confidence_low": "Low confidence",
    "match_kind_address": "house number",
    "match_kind_street": "street name",
    "match_kind_place": "place name",
    "match_kind_area": "area",
    "add_from_address": "Find address",
    "fill_names": "Fill in addresses",
    "fill_names_tip": "Find the address of each point without a name",
    "names_none": "All points have a name, or the list is empty.",
    "names_many": "Points without a name: {n}. Each one uses 1 request. Continue?",
    "names_some": "{n} of {total} points got an address. There is no address near the others.",
    "names_done": "Points that got an address: {n}.",
    "queue_progress": "Finding addresses: {done} of {total}.",
    "queue_waiting": (
        "Finding addresses: {done} of {total}. This is the limit per minute. The search "
        "continues in {seconds} seconds."
    ),
    "queue_stop": "Stop",

    # ── Nearby places ──
    "nearby_title": "Nearby Places",
    "nearby_centre": "Centre of the search",
    "nearby_what": "Search for",
    "nearby_by_category": "Type of place",
    "nearby_by_text": "Name of place",
    "nearby_text_placeholder": "Example: Indomaret",
    "nearby_radius": "Radius",
    "nearby_limit": "Maximum number",
    "nearby_hint": (
        "Select a row to see the place on the map. To use all places in the route window, "
        "click “From layer” there and choose Nearby places."
    ),
    "nearby_compute": "Find places",
    "nearby_loading": "Finding places…",
    "nearby_none": "No place matches. Try a larger radius.",
    "nearby_item": "{rank}. {name} ({distance} m)",
    "nearby_done": (
        "Places added to the map: {n}. The distance is a straight line, not along the road."
    ),
    "category_minimarket": "Convenience store",
    "category_supermarket": "Supermarket",
    "category_market": "Market",
    "category_mall": "Mall",
    "category_laundry": "Laundry",
    "category_restaurant": "Restaurant",
    "category_cafe": "Cafe",
    "category_kos": "Boarding house (kos)",
    "category_hotel": "Hotel",
    "category_school": "School",
    "category_university": "University",
    "category_hospital": "Hospital",
    "category_clinic": "Clinic",
    "category_pharmacy": "Pharmacy",
    "category_bank": "Bank",
    "category_atm": "ATM",
    "category_mosque": "Mosque",
    "category_church": "Church",
    "category_fuel": "Fuel station",
    "category_parking": "Parking",
    "category_bus_stop": "Bus stop",
    "category_station": "Station",
    "category_police": "Police station",
    "category_park": "Park",

    # ── Geocode table ──
    "table_title": "Geocode Table",
    "table_source": "Table",
    "table_columns": "Address columns",
    "table_suffix": "Add to the end",
    "table_suffix_placeholder": "Bandung, Jawa Barat",
    "table_example": "Text for the first row: {address}",
    "table_rows": "Rows",
    "table_start": "Start from row",
    "table_count": "Number of rows",
    "table_quota_hint": (
        "Each address uses 1 unit of quota. The Free plan has 100 units per day and 10 "
        "requests per minute, so 100 addresses take about 10 minutes."
    ),
    "table_file_filter": "Tables (*.csv *.xlsx)",
    "table_file_failed": "QGIS could not read this file as a table.",
    "table_compute": "Find addresses",
    "table_no_source": "Choose a CSV or XLSX file, or add a table to the project.",
    "table_no_columns": "Turn on at least one address column.",
    "table_no_addresses": "The rows that you chose have no address.",
    "table_layer": "Addresses: {name}",
    "table_done": (
        "{found} of {rows} rows got a point. Low confidence: {low}. You can move the points "
        "with the QGIS Vertex Tool. This layer is temporary, so save it to a file."
    ),
    "table_continue": "Stopped before row {row}. Run it again to continue from there.",

    # ── Vehicle ──
    "vehicle_label": "Vehicle",
    "mode_car": "Car",
    "mode_auto": "Car",
    "mode_motorcycle": "Motorcycle",
    "mode_motor-scooter": "Scooter",
    "mode_motor_scooter": "Scooter",
    "mode_taxi": "Taxi",
    "mode_van": "Van",
    "mode_light-truck-4t": "Light truck 4 t",
    "mode_truck": "Truck",
    "mode_bus": "Bus",
    "mode_bicycle": "Bicycle",
    "mode_bike": "Bicycle",
    "mode_pedestrian": "Walking",
    "mode_foot": "Walking",
    "size_van": "Fixed size: height 2.3 m, width 1.9 m, length 5.5 m, weight 3.5 t.",
    "size_light-truck-4t": "Fixed size: height 3.2 m, width 2.2 m, length 7 m, weight 8 t.",
    "vehicle_size": "Truck size",
    "height": "Height",
    "width": "Width",
    "length": "Length",
    "weight": "Weight",
    "speed": "Speed",
    "bike_label": "Bicycle",
    "bike_road": "Road",
    "bike_hybrid": "Hybrid",
    "bike_cross": "Cross",
    "bike_mountain": "Mountain",
    "walk_label": "Walking",
    "preference_label": "Road preferences",
    "shortest": "Prefer the shortest distance over the fastest time",
    "use_living_streets": "Living streets",
    "use_tracks": "Tracks",
    "preference_hint": "0 means avoid, 1 means prefer.",

    # ── Route window ──
    "route_title": "Compute Route",
    "route_compute": "Compute route",
    "need_two_points": "Add at least 2 points",
    "tab_points": "Points",
    "tab_vehicle": "Vehicle",
    "tab_options": "Options",
    "points_label": "Route points",
    "add_from_map": "Click on map",
    "add_from_file": "From file",
    "add_from_layer": "From layer",
    "col_name": "Name",
    "col_lat": "Lat",
    "col_lon": "Lon",
    "point_count": "{n} points",
    "unnamed_point": "Unnamed",
    "move_up": "Move up",
    "move_down": "Move down",
    "load_points": "Load points",
    "layer_label": "Layer:",
    "points_file_filter": "Point files (*.csv *.xlsx *.geojson *.json *.kml)",
    "load_failed": "Could not load the points: {error}",
    "no_vector_layer": "This project has no suitable layer.",
    "invalid_points": "The coordinates in row {rows} are not valid.",
    "order_label": "Order",
    "start_from": "Start from",
    "end_at": "End at",
    "roundtrip": "Return to the start point",
    "optimize_order": "Find the fastest order of stops",
    "optimize_nusaroad": "On NusaRoad, this is only in the Custom API plan.",
    "start_equals_end": (
        "The start and end points are the same. Choose another point, or turn on "
        "“Return to the start point”."
    ),
    "avoid_label": "Avoid",
    "avoid_motorway": "Motorways",
    "avoid_toll": "Toll roads",
    "avoid_ferry": "Ferries",
    "avoid_track": "Tracks",
    "avoid_living_street": "Living streets",
    "time_label": "Time",
    "time_now": "Now",
    "time_depart": "Depart at",
    "time_arrive": "Arrive by",
    "plate_label": "Last digit of the plate",
    "plate_off": "Ignore",
    "plate_odd": "Odd",
    "plate_even": "Even",
    "plate_hint": (
        "For the odd-even rule in Jakarta, on the date and time of departure. "
        "The full plate number is not necessary."
    ),
    "rules_on": "The result does not use the odd-even roads that are closed to your plate.",
    "rules_left": (
        "The odd-even rule applies to your plate. {distance} of this route is still on those "
        "roads, because there is no other way."
    ),
    "rules_off": "The odd-even rule does not apply to your plate at this departure time.",
    "tolls_label": "Toll prices",
    "tolls_add": "Add toll prices",
    "tolls_hint": "The total is in the directions panel, with the price of each section.",
    "toll_class_label": "Truck toll class",
    "toll_class_auto": "Automatic",
    "toll_class_hint": "Automatic uses the weight of the truck. Without your own size, this is class V.",
    "toll_title": "Toll price",
    "toll_class": "Class {name}",
    "toll_none": "No toll roads",
    "toll_unknown": "Price not known",
    "toll_at_least": "At least {total}",
    "toll_partial": "The total is not complete. NusaRoad has no price yet for: {names}.",
    "toll_press": (
        "Some prices come from news about price increases, not yet from the official BPJT table."
    ),
    "outside_title": "Points outside Indonesia",
    "outside_body": (
        "NusaRoad covers Indonesia only. These points are outside:\n\n{points}\n\n"
        "Send the request anyway?"
    ),
    "reset_tip": "Clear the points and set all choices back to the default",
    "preset": "Presets",
    "preset_save": "Save preset…",
    "preset_load": "Open preset…",
    "preset_saved": "Preset saved: {path}",
    "preset_loaded": "Preset opened: {path}",
    "preset_failed": "Preset failed: {error}",
    "tip_link": "☕ Buy me a coffee",

    # ── Picking a point ──
    "pick_on_map": "Pick on map",
    "pick_hint": "Click one point on the map. The Routing Plan window then opens again.",

    # ── Progress and errors ──
    "calculating_route": "Calculating route…",
    "route_cancelled": "Route calculation cancelled",
    "route_failed": "Failed to compute route",
    "render_failed": "Could not draw the route: {error}",
    "no_route_title": "No route found",
    "no_route_message": (
        "No route connects these points.\n\n"
        "Things to try:\n"
        "1. Move the points closer to a main road\n"
        "2. Choose another vehicle\n"
        "3. Make sure that roads connect all points, and that none is in the sea, "
        "in a forest, or on an island without a bridge or ferry\n\n"
        "Server message:\n{detail}"
    ),
    "error_no_route": "No route found. Move the points closer to a road. ({detail})",
    "out_of_coverage": "A point is outside the area of the road data. {detail}",
    "error_with_code": "{message} (code {code})",
    "error_network": "Could not reach the server. Check your internet connection. ({detail})",
    "error_demo_limit": (
        "This request is over the limit of the demo mode. Use fewer points, less time, "
        "less distance or fewer contours, or use your own API key. A Free account costs "
        "nothing."
    ),
    "error_demo_quota": (
        "The demo mode has no requests left for now. Try again later, or use your own "
        "API key. A Free account costs nothing."
    ),
    "error_demo_feature": (
        "The demo mode does not have this feature. Map matching and the fastest order of "
        "stops need an API key with the Custom API plan."
    ),
    "error_demo_unavailable": (
        "The NusaRoad demo mode is not available now. Use your own API key. A Free "
        "account costs nothing."
    ),
    "error_auth": "The NusaRoad API key is wrong or revoked.",
    "error_auth_browser_key": (
        "This API key works only for some websites. For QGIS, create a key with "
        "“Allowed domains” empty."
    ),
    "error_plan": (
        "The plan of your API key does not include this feature. Map matching and "
        "the fastest order of stops need the Custom API plan."
    ),
    "error_too_large": (
        "The request is over the limits of your plan. Use fewer points or contours, "
        "or a shorter time or distance."
    ),
    "error_rate_limited": "Too many requests. Try again in {seconds} seconds.",
    "error_quota": "The quota of your API key is used up for this period.",
    "error_unavailable": "The server is not available now. Try again in a few minutes.",
    "error_unsupported": "This route source does not have that feature.",
    "error_needs_key": "This feature needs a NusaRoad API key. A Free account costs nothing.",
    "error_fleet_too_large": (
        "Too many locations or vehicles for your plan. The Free plan permits 20 different "
        "locations, with the depot, and 5 vehicles."
    ),

    # ── Isochrones ──
    "iso_title": "Isochrones",
    "iso_origin": "Origin",
    "iso_contours_label": "Contours",
    "iso_metric_time": "Time",
    "iso_metric_distance": "Distance",
    "iso_add_contour": "Add contour",
    "iso_remove_contour": "Remove last",
    "minutes_suffix": " min",
    "iso_shape_label": "Area shape",
    "iso_denoise": "Remove small areas",
    "iso_generalize": "Simplify lines",
    "iso_shape_hint": "1 keeps only the largest area. 0 keeps all areas.",
    "iso_compute": "Compute isochrones",
    "iso_loading": "Computing isochrones…",
    "iso_done": "The isochrones are on the map.",
    "iso_layer_name": "Isochrones",

    # ── OD Matrix ──
    "matrix_title": "OD Matrix",
    "matrix_sources": "Origins",
    "matrix_targets": "Destinations",
    "matrix_export_csv": "Export CSV",
    "matrix_draw_lines": "Draw connecting lines on the map",
    "matrix_compute": "Compute matrix",
    "matrix_loading": "Computing matrix…",
    "matrix_done": "{n} pairs computed. The table is in the Layers panel.",
    "matrix_no_sources": "Add at least one origin.",
    "matrix_no_targets": "Add at least one destination.",

    # ── Fleet ──
    "fleet_title": "Fleet Routes",
    "fleet_depot": "Depot",
    "fleet_return": "Return to the depot",
    "fleet_stops": "Stops",
    "fleet_vehicles": "Vehicles",
    "fleet_vehicles_hint": (
        "The plate is for the odd-even rule in Jakarta, for cars, vans and trucks only."
    ),
    "fleet_add_vehicle": "Add vehicle",
    "fleet_capacity_prefix": "Max. stops: ",
    "fleet_plate": "Plate: {plate}",
    "fleet_service": "Time at each stop",
    "fleet_compute": "Divide the stops",
    "fleet_loading": "Dividing the stops over the vehicles…",
    "fleet_no_stops": "Add at least one stop.",
    "fleet_done": (
        "Stops: {stops}. Vehicles: {vehicles}. Total: {distance}, {duration} on the road. "
        "The order and arrival times are in the Fleet stops layer."
    ),
    "fleet_tolls": "Toll price: {total}.",
    "fleet_idle": "Not needed: vehicle {numbers}.",
    "fleet_left": (
        "Stops without a vehicle: {n}. Add a vehicle, or let each vehicle take more stops."
    ),
    "fleet_unreachable": "No road goes to the stops in row {rows}. Try to move the points.",

    # ── Map matching ──
    "match_title": "Map Matching",
    "match_source_label": "GPS trace",
    "match_shape_match": "Matching method",
    "match_walk_or_snap": "Automatic",
    "match_map_snap": "Snap to roads",
    "match_edge_walk": "Follow exactly",
    "match_shape_hint": "Use “Follow exactly” only for a trace that comes from a route.",
    "match_compute": "Match trace",
    "match_with_attributes": "Get road segment attributes",
    "match_confidence": "Trace matched. Confidence {conf}%.",
    "match_done": "Trace matched.",
    "match_loading": "Matching the trace to roads…",

    # ── Line sources ──
    "trace_route": "Last route",
    "trace_layer": "Layer",
    "trace_file": "File",
    "trace_polyline": "Polyline",
    "trace_empty": "The line needs at least 2 points.",
    "trace_no_route": "There is no route yet. Compute a route first.",
    "choose_file": "Choose file…",
    "polyline_placeholder": "Paste an encoded polyline (precision 6)",
    "polyline_invalid": "Could not read the polyline. Use precision 6.",

    # ── Expansion ──
    "exp_title": "Expansion (Debug)",
    "exp_action": "Search type",
    "exp_action_route": "Route",
    "exp_action_isochrone": "15-minute isochrone",
    "exp_action_sources_to_targets": "Matrix",
    "exp_destination": "Destination",
    "exp_skip_opposites": "Skip opposite directions",
    "exp_properties_label": "Attributes",
    "exp_compute": "Compute expansion",
    "exp_loading": "Computing expansion…",
    "exp_done": "The expansion is on the map.",

    # ── Elevation ──
    "elev_title": "Elevation Profile",
    "elev_source_label": "Line",
    "elev_resample": "Distance between samples",
    "elev_no_resample": "Each point of the line",
    "elev_compute": "Compute elevation",
    "elev_export_csv": "Export CSV",
    "elev_loading": "Computing elevation…",
    "elev_done": "Elevation computed. The table is in the Layers panel.",

    # ── Snap to Road ──
    "locate_title": "Snap to Road",
    "locate_input_label": "Point",
    "locate_count": "Number of results",
    "col_distance": "Distance",
    "col_road_class": "Road class",
    "locate_compute": "Find roads",
    "locate_no_results": "There is no road near this point.",
    "locate_done": "Roads found: {n}.",
    "locate_loading": "Finding the nearest roads…",

    # ── Directions panel ──
    "directions": "Directions",
    "route_summary": "Points: {points} · Legs: {legs}",
    "export_label": "Export",
    "export_html_tip": "HTML page with an interactive map",
    "export_geojson_tip": "Route and maneuvers as GeoJSON",
    "export_kml_tip": "Route and maneuvers as KML",
    "export_gpkg_tip": "Route and maneuver layers as GeoPackage",
    "archive": "Archive",
    "archive_tip": "Keep this route in its own layer group, so that the next route does not replace it",
    "archive_name": "Group name:",
    "archive_empty": "There is no route to archive.",
    "archive_done": "Route archived as “{name}”.",
    "clear_route": "Remove route",
    "clear_route_tip": "Remove this route from the map and close the panel",
    "html_saved": "HTML saved: {path}",
    "geojson_saved": "GeoJSON saved: {path}",
    "kml_saved": "KML saved: {path}",
    "gpkg_saved": "GeoPackage saved: {path}",
    "export_html_failed": "Failed to export HTML: {error}",
    "export_geojson_failed": "Failed to export GeoJSON: {error}",
    "export_kml_failed": "Failed to export KML: {error}",
    "export_gpkg_failed": "Failed to export GPKG: {error}",
    "layer_not_available": "Route layer not available for export",
    "html_filter": "HTML (*.html)",
    "geojson_filter": "GeoJSON (*.geojson)",
    "kml_filter": "KML (*.kml)",
    "gpkg_filter": "GeoPackage (*.gpkg)",

    # ── Settings ──
    "settings_menu": "Settings",
    "settings_title": "Routing Plan Settings",
    "settings_saved": "Settings saved",
    "key_label": "NusaRoad API key",
    "key_hint": (
        "Without a key, NusaRoad runs in demo mode with small limits. When you create a "
        "key, leave “Allowed domains” empty. QGIS stores the key encrypted, and can ask "
        "for your master password."
    ),
    "key_create": "Create a key on the {link}.",
    "key_link": "API keys page",
    "key_stored": "A key is stored. Type here to replace it.",
    "key_remove": "Remove key",
    "key_not_saved": (
        "The API key was not saved, because the QGIS authentication storage is "
        "locked. Enter the QGIS master password, then try again."
    ),
    "valhalla_url": "Valhalla server address",
    "valhalla_hint": (
        "Leave this empty to use the public Valhalla server of FOSSGIS, for light "
        "use only. You can also enter the address of your own server."
    ),
    "osrm_url": "OSRM server address",
    "osrm_hint": "Leave this empty to use the public OSRM demo server.",
    "language": "Language of directions",
    "units": "Distance units",
    "units_km": "Kilometres",
    "units_miles": "Miles",
    "timeout": "Request timeout",
    "seconds_suffix": " s",
    "auto_clear_previous": "Replace the previous result when you compute again",
    "privacy_notice": (
        "The coordinates of your points go to the route source that you choose. The "
        "addresses and place names that you search for go to NusaRoad."
    ),
    "data_notice": "Road data © {osm} contributors. {fix}",
    "fix_the_map": "Report a map error",
    "reset_default": "Restore defaults",
}
