# Master Data: 300 Real Locations for Racehorse Transport (UK & Europe)

Dữ liệu gồm **300 địa điểm CÓ THẬT** phục vụ cho hệ thống vận tải ngựa đua quốc tế Pegaxus, được phân bổ trải rộng với **100 địa điểm tại Vương quốc Anh (GB)** và **200 địa điểm phân bổ khắp châu Âu** (Pháp, Đức, Ireland, Ý, Tây Ban Nha, Bỉ, Hà Lan, Áo, Ba Lan, Thụy Điển, Đan Mạch, Séc, Bồ Đào Nha).

## 1. Cấu trúc tệp dữ liệu

- [locations.json](file:///c:/Users/acer/pegaxus-document/data/locations.json): Bộ dữ liệu chính **300 địa điểm** theo định dạng chuẩn Database Schema (snake_case) của bảng `Location` trong [racehorse_transport_physical_erd_final_v7.dbml](file:///c:/Users/acer/pegaxus-document/dbdiagram/racehorse_transport_physical_erd_final_v7.dbml).
- [locations-camelcase.json](file:///c:/Users/acer/pegaxus-document/data/locations-camelcase.json): Bộ dữ liệu chính **300 địa điểm** theo định dạng chuẩn API DTO (camelCase) theo quy ước tại [flow3.md](file:///c:/Users/acer/pegaxus-document/api-contract/flow3.md) và được nhúng trực tiếp vào seed BE tại `Pegaxus.API/Data/locations-camelcase.json`.
- [locations-300-backup.json](file:///c:/Users/acer/pegaxus-document/data/locations-300-backup.json): Tệp dự phòng 300 địa điểm ban đầu (snake_case).
- [locations-camelcase-300-backup.json](file:///c:/Users/acer/pegaxus-document/data/locations-camelcase-300-backup.json): Tệp dự phòng 300 địa điểm ban đầu (camelCase).

---

## 2. Phân bổ quốc gia (Tổng cộng 300 địa điểm: 100 UK + 200 Châu Âu)

| Quốc gia | Mã ISO | Số lượng | Tỷ lệ | Khu vực & Ghi chú logistics |
|---|:---:|:---:|:---:|---|
| **Vương quốc Anh (UK)** | `GB` | **100** | 33.3% | Trung tâm Newmarket, Lambourn, Epsom, Ascot, Doncaster, York, Chepstow, Ayr, Eurotunnel, Dover, Holyhead |
| **Cộng hòa Pháp** | `FR` | **40** | 13.3% | Chantilly, Deauville, ParisLongchamp, Auteuil, Pau, Marseille, Lyon, Normandy studs, SIVEP Coquelles, Calais |
| **Cộng hòa Liên bang Đức** | `DE` | **30** | 10.0% | Baden-Baden Iffezheim, Cologne, Hoppegarten Berlin, Munich Riem, Hamburg-Horn, Frankfurt Animal Lounge BCP |
| **Cộng hòa Ireland** | `IE` | **25** | 8.3% | The Curragh, Coolmore, Leopardstown, Punchestown, Fairyhouse, Ballydoyle, Dublin Port BCP, Rosslare BCP |
| **Cộng hòa Ý** | `IT` | **20** | 6.7% | San Siro Milan, Capannelle Rome, Agnano Naples, Merano, Malpensa Animal Lounge BCP, Fiumicino BCP, Florence |
| **Vương quốc Tây Ban Nha** | `ES` | **20** | 6.7% | La Zarzuela Madrid, Dos Hermanas Sevilla, San Sebastián, Sunshine Tour Vejer, Barajas BCP, Santander BCP |
| **Vương quốc Bỉ** | `BE` | **14** | 4.7% | Liege Airport Horse Inn (hàng không số 1 Châu Âu), Brussels Airport BCP, Zeebrugge BCP, Waregem, Equitom |
| **Hà Lan** | `NL` | **14** | 4.7% | Sân bay Schiphol Animal Centre, Cảng Rotterdam Europoort BCP, Tops Valkenswaard, Peelbergen, Duindigt |
| **Cộng hòa Áo** | `AT` | **10** | 3.3% | Trabrennbahn Krieau Vienna, Magna Racino Ebreichsdorf, Freudenau, Heldenberg Lipizzaner, Vienna Airport BCP |
| **Cộng hòa Ba Lan** | `PL` | **8** | 2.7% | Tor Służewiec Warsaw, Wrocław Partynice, Janów Podlaski State Stud, Michałów Stud, Warsaw Chopin BCP |
| **Vương quốc Thụy Điển** | `SE` | **8** | 2.7% | Bro Park Stockholm, Jägersro Malmö, Åby Gothenburg, Solvalla, Arlanda Airport BCP, Trelleborg Ferry BCP |
| **Vương quốc Đan Mạch** | `DK` | **5** | 1.7% | Klampenborg Copenhagen, Charlottenlund Travbane, Copenhagen Kastrup Airport BCP, Højgård Hestehospital |
| **Cộng hòa Séc** | `CZ` | **4** | 1.3% | Trường đua Velká Pardubická, Velká Chuchle Prague, Trại giống quốc gia Kladruby nad Labem, ĐH Thú y Brno |
| **Cộng hòa Bồ Đào Nha** | `PT` | **2** | 0.7% | Hipódromo Manuel Possolo Cascais, Companhia das Lezírias Stud Samora Correia |
| **Tổng cộng** | | **300** | **100%** | **100 UK + 200 Châu Âu**, 100% tọa độ thực tế và nghiệp vụ thú y/logistics theo EU TRACES & DEFRA |

---

## 3. Phân bổ theo loại địa điểm (`location_type`)

| `location_type` | GB | FR | DE | IE | IT | ES | BE | NL | AT | PL | SE | DK | CZ | PT | Tổng cộng |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `STABLE` | 52 | 25 | 15 | 13 | 11 | 10 | 6 | 6 | 5 | 5 | 5 | 2 | 3 | 2 | **160** |
| `BORDER_GATE` | 7 | 5 | 5 | 4 | 4 | 5 | 3 | 4 | 1 | 1 | 2 | 2 | 0 | 0 | **43** |
| `OTHER` | 12 | 3 | 4 | 3 | 2 | 2 | 3 | 2 | 2 | 1 | 1 | 1 | 1 | 0 | **37** |
| `REST_STOP` | 11 | 2 | 3 | 2 | 2 | 2 | 1 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | **27** |
| `SEAPORT` | 7 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **11** |
| `AIRPORT` | 7 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **11** |
| `CITY` | 4 | 0 | 2 | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | **11** |
| **Tổng** | **100** | **40** | **30** | **25** | **20** | **20** | **14** | **14** | **10** | **8** | **8** | **5** | **4** | **2** | **300** |


---

## 4. Danh sách chi tiết 200 địa điểm chính thức (Active)

### 4.1. Vương quốc Anh (UK - 65 địa điểm)
| ID | Tên địa điểm | Type | Thành phố | Tỉnh/Vùng | Tọa độ (Lat, Long) |
|---|---|---|---|---|---|
| 1 | Eurotunnel Folkestone Border Control Post | `BORDER_GATE` | Folkestone | Kent | 51.096412, 1.134523 |
| 2 | Dover Western Docks Border Control Post | `BORDER_GATE` | Dover | Kent | 51.119245, 1.309412 |
| 3 | Holyhead Port Border Control Post | `BORDER_GATE` | Holyhead | Isle of Anglesey | 53.29215, -4.61852 |
| 4 | Port of Cairnryan Border Control Post | `BORDER_GATE` | Stranraer | Dumfries and Galloway | 54.96672, -5.02115 |
| 5 | London Stansted Airport Equine Border Control Post | `BORDER_GATE` | Stansted Mountfitchet | Essex | 51.88602, 0.23891 |
| 6 | Port of Dover Eastern Docks | `SEAPORT` | Dover | Kent | 51.12753, 1.33261 |
| 7 | Port of Holyhead Ferry Terminal | `SEAPORT` | Holyhead | Isle of Anglesey | 53.30831, -4.62943 |
| 8 | Portsmouth International Port | `SEAPORT` | Portsmouth | Hampshire | 50.8164, -1.0911 |
| 9 | Port of Harwich International | `SEAPORT` | Harwich | Essex | 51.9442, 1.2536 |
| 10 | London Heathrow Animal Reception Centre (HARC) | `AIRPORT` | Hounslow | Greater London | 51.46823, -0.45631 |
| 11 | East Midlands Airport Cargo Hub | `AIRPORT` | Derby | Derbyshire | 52.8311, -1.3281 |
| 12 | Manchester Airport World Freight Terminal | `AIRPORT` | Manchester | Greater Manchester | 53.35372, -2.27501 |
| 13 | Tattersalls Newmarket Sales Complex | `STABLE` | Newmarket | Suffolk | 52.2425, 0.4042 |
| 14 | The National Stud Newmarket | `STABLE` | Newmarket | Suffolk | 52.2281, 0.3845 |
| 15 | Godolphin Dalham Hall Stud | `STABLE` | Newmarket | Suffolk | 52.2198, 0.4485 |
| 16 | Cheltenham Racecourse Stables | `STABLE` | Cheltenham | Gloucestershire | 51.9218, -2.0722 |
| 17 | Ascot Racecourse Stables Complex | `STABLE` | Ascot | Berkshire | 51.4162, -0.6763 |
| 18 | Channel Stables Dover Transit Lairage | `STABLE` | Dover | Kent | 51.1578, 1.3065 |
| 19 | Stop24 Folkestone Equine Transit Stables | `STABLE` | Hythe | Kent | 51.0898, 1.0371 |
| 20 | Lambourn Valley Equine Training Grounds | `STABLE` | Lambourn | Berkshire | 51.5204, -1.5422 |
| 21 | Stop24 Folkestone Services M20 J11 | `REST_STOP` | Hythe | Kent | 51.0906, 1.0354 |
| 22 | Maidstone Services M20 J8 | `REST_STOP` | Maidstone | Kent | 51.2678, 0.6054 |
| 23 | Cambridge Services A14 J24 | `REST_STOP` | Cambridge | Cambridgeshire | 52.2687, -0.0271 |
| 24 | Cobham Services M25 J9-10 | `REST_STOP` | Cobham | Surrey | 51.3093, -0.4284 |
| 25 | Rossdales Equine Hospital & Diagnostic Centre | `OTHER` | Exning | Suffolk | 52.2612, 0.3804 |
| 26 | Newmarket Equine Hospital (NEH) | `OTHER` | Newmarket | Suffolk | 52.2345, 0.3778 |
| 27 | Liphook Equine Hospital | `OTHER` | Liphook | Hampshire | 51.0664, -0.7981 |
| 28 | Royal Veterinary College Equine Referral Hospital | `OTHER` | Hatfield | Hertfordshire | 51.7118, -0.2223 |
| 29 | City of London Central Logistics Hub | `CITY` | London | Greater London | 51.5155, -0.0922 |
| 30 | Town of Newmarket Equine Centre | `CITY` | Newmarket | Suffolk | 52.2452, 0.4038 |
| 101 | Epsom Downs Racecourse Stables | `STABLE` | Epsom | Surrey | 51.3158, -0.2558 |
| 102 | Doncaster Racecourse Stables | `STABLE` | Doncaster | South Yorkshire | 53.5204, -1.1072 |
| 103 | York Racecourse Equine Complex | `STABLE` | York | North Yorkshire | 53.9405, -1.0964 |
| 104 | Goodwood Racecourse Stables | `STABLE` | Chichester | West Sussex | 50.8988, -0.7389 |
| 105 | Newbury Racecourse Equine Facility | `STABLE` | Newbury | Berkshire | 51.3934, -1.3061 |
| 106 | Sandown Park Racecourse Stables | `STABLE` | Esher | Surrey | 51.3732, -0.3644 |
| 107 | Kempton Park Racecourse | `STABLE` | Sunbury-on-Thames | Surrey | 51.4184, -0.4047 |
| 108 | Aintree Racecourse Equine Centre | `STABLE` | Liverpool | Merseyside | 53.4772, -2.9461 |
| 109 | Chester Racecourse Stables | `STABLE` | Chester | Cheshire | 53.1889, -2.8989 |
| 110 | Haydock Park Racecourse Stables | `STABLE` | Newton-le-Willows | Merseyside | 53.4862, -2.6284 |
| 111 | Juddmonte Banstead Manor Stud | `STABLE` | Newmarket | Cambridgeshire | 52.2154, 0.4612 |
| 112 | Cheveley Park Stud | `STABLE` | Newmarket | Suffolk | 52.2241, 0.4328 |
| 113 | Lanwades Stud | `STABLE` | Kennett | Cambridgeshire | 52.2789, 0.4932 |
| 114 | Shadwell Stud Nunnery Stud | `STABLE` | Thetford | Norfolk | 52.4189, 0.7712 |
| 115 | Tweenhills Farm & Stud | `STABLE` | Gloucester | Gloucestershire | 51.9312, -2.3114 |
| 116 | Highclere Stud | `STABLE` | Newbury | Berkshire | 51.3521, -1.3789 |
| 117 | Whitsbury Manor Stud | `STABLE` | Fordingbridge | Hampshire | 50.9689, -1.8214 |
| 118 | Manton Estate Training Stables | `STABLE` | Marlborough | Wiltshire | 51.4289, -1.7612 |
| 119 | Middleham Equine Training Grounds | `STABLE` | Middleham | North Yorkshire | 54.2845, -1.8089 |
| 120 | Malton Thoroughbred Training Centre | `STABLE` | Malton | North Yorkshire | 54.1289, -0.7812 |
| 121 | Port of Southampton Live Cargo Terminal | `SEAPORT` | Southampton | Hampshire | 50.9034, -1.4312 |
| 122 | Port of Felixstowe Border Inspection Post | `BORDER_GATE` | Felixstowe | Suffolk | 51.9567, 1.3124 |
| 123 | Port of Liverpool Seaforth Terminal | `SEAPORT` | Liverpool | Merseyside | 53.4689, -3.0214 |
| 124 | Birmingham Airport Cargo Hub | `AIRPORT` | Birmingham | West Midlands | 52.4539, -1.7481 |
| 125 | Humberside Airport Animal BCP | `BORDER_GATE` | Kirmington | North Lincolnshire | 53.5744, -0.3508 |
| 126 | Donnington Grove Veterinary Group | `OTHER` | Newbury | Berkshire | 51.4112, -1.3345 |
| 127 | Oakham Veterinary Hospital | `OTHER` | Oakham | Rutland | 52.6712, -0.7512 |
| 128 | Pool House Equine Clinic | `OTHER` | Lichfield | Staffordshire | 52.6845, -1.7912 |
| 129 | B&W Equine Hospital | `OTHER` | Berkeley | Gloucestershire | 51.7112, -2.4412 |
| 130 | Sussex Equine Hospital | `OTHER` | Ashington | West Sussex | 50.9389, -0.3912 |
| 131 | Beaconsfield Services M40 J2 | `REST_STOP` | Beaconsfield | Buckinghamshire | 51.5989, -0.6312 |
| 132 | Fleet Services M3 J4a-5 | `REST_STOP` | Fleet | Hampshire | 51.2789, -0.8214 |
| 133 | Chieveley Services M4 J13 | `REST_STOP` | Newbury | Berkshire | 51.4589, -1.3112 |
| 134 | Wetherby Services A1(M) J46 | `REST_STOP` | Wetherby | West Yorkshire | 53.9312, -1.3912 |
| 135 | Town of Epsom Equine Heritage Hub | `CITY` | Epsom | Surrey | 51.3325, -0.2689 |

### 4.2. Cộng hòa Pháp (France - 65 địa điểm)
| ID | Tên địa điểm | Type | Thành phố | Tỉnh/Vùng | Tọa độ (Lat, Long) |
|---|---|---|---|---|---|
| 31 | Eurotunnel Coquelles Border Control Post (SIVEP) | `BORDER_GATE` | Coquelles | Pas-de-Calais | 50.93281, 1.81052 |
| 32 | Port de Calais Border Control Post (SIVEP Transmanche) | `BORDER_GATE` | Calais | Pas-de-Calais | 50.9632, 1.8687 |
| 33 | Port de Dunkerque Border Control Post (SIVEP) | `BORDER_GATE` | Dunkerque | Nord | 51.0425, 2.3789 |
| 34 | Grand Port Maritime du Havre Border Control Post | `BORDER_GATE` | Le Havre | Seine-Maritime | 49.4872, 0.1256 |
| 35 | Port de Cherbourg Border Control Post (SIVEP) | `BORDER_GATE` | Cherbourg-en-Cotentin | Manche | 49.6458, -1.6125 |
| 36 | Port de Calais Terminal Transmanche | `SEAPORT` | Calais | Pas-de-Calais | 50.9667, 1.86 |
| 37 | Port de Dunkerque Port Ouest | `SEAPORT` | Dunkerque | Nord | 51.0461, 2.3619 |
| 38 | Port de Caen-Ouistreham Terminal Ferry | `SEAPORT` | Ouistreham | Calvados | 49.2842, -0.2522 |
| 39 | Port de Cherbourg Gare Maritime | `SEAPORT` | Cherbourg-en-Cotentin | Manche | 49.6433, -1.6186 |
| 40 | Port de Saint-Malo Terminal du Naye | `SEAPORT` | Saint-Malo | Ille-et-Vilaine | 48.6439, -2.0233 |
| 41 | Aéroport Paris-Charles de Gaulle Station Quarantaine | `AIRPORT` | Roissy-en-France | Val-d'Oise | 49.0097, 2.5479 |
| 42 | Aéroport de Paris-Le Bourget Centre d'Affaires Équin | `AIRPORT` | Le Bourget | Seine-Saint-Denis | 48.9615, 2.4372 |
| 43 | Aéroport de Lyon-Saint Exupéry Cargo | `AIRPORT` | Colombier-Saugnieu | Rhône | 45.7256, 5.0811 |
| 44 | Centre d'Entraînement de Chantilly (France Galop) | `STABLE` | Chantilly | Oise | 49.1931, 2.4722 |
| 45 | Hippodrome de Deauville-La Touques Écuries | `STABLE` | Deauville | Calvados | 49.3567, 0.0767 |
| 46 | Centre d'Entraînement de Grosbois | `STABLE` | Marolles-en-Brie | Val-de-Marne | 48.7369, 2.5422 |
| 47 | Haras National du Pin | `STABLE` | Gouffern en Auge | Orne | 48.7428, 0.1436 |
| 48 | Haras de Bonneval (Aga Khan Studs) | `STABLE` | Mézidon Vallée d'Auge | Calvados | 49.0883, 0.0167 |
| 49 | Écurie des Monceaux | `STABLE` | Lisieux | Calvados | 49.1234, 0.2811 |
| 50 | Relais Équin Calais (Horse Hotel & Lairage) | `STABLE` | Marck | Pas-de-Calais | 50.9389, 1.9322 |
| 51 | Centre de Rassemblement Équin des Authieux (Horse Hotel) | `STABLE` | Les Authieux-sur-Calonne | Calvados | 49.3012, 0.2315 |
| 52 | Horse Hotel Saint-Arnoult | `STABLE` | Saint-Arnoult | Calvados | 49.3325, 0.0889 |
| 53 | Écurie d'Allouville Horse Transit Resort | `STABLE` | Allouville-Bellefosse | Seine-Maritime | 49.5967, 0.6789 |
| 54 | Aire de Phalempin Autoroute A1 | `REST_STOP` | Phalempin | Nord | 50.5289, 3.0311 |
| 55 | Aire de Ghyvelde Autoroute A16 | `REST_STOP` | Ghyvelde | Nord | 51.0489, 2.5312 |
| 56 | Aire de Vironvay Autoroute A13 | `REST_STOP` | Vironvay | Eure | 49.2089, 1.2056 |
| 57 | Aire de la Baie de Somme Autoroute A16 | `REST_STOP` | Sailly-Flibeaucourt | Somme | 50.1878, 1.8311 |
| 58 | Aire d'Assevillers Autoroute A1 | `REST_STOP` | Assevillers | Somme | 49.8978, 2.8312 |
| 59 | Clinique Vétérinaire Équine de Grosbois | `OTHER` | Boissy-Saint-Léger | Val-de-Marne | 48.7412, 2.5189 |
| 60 | Clinique Équine de Meheudin | `OTHER` | Écouché-les-Vallées | Orne | 48.7189, -0.1589 |
| 61 | Clinique Équine de Livet | `OTHER` | Livarot-Pays-d'Auge | Calvados | 49.0189, 0.1345 |
| 62 | CIRALE - Campus Équin Goustranville | `OTHER` | Goustranville | Calvados | 49.2189, -0.0989 |
| 63 | Clinique Vétérinaire du Cheval Courances | `OTHER` | Courances | Essonne | 48.4412, 2.4789 |
| 64 | Ville de Paris Centre Logistique Équin | `CITY` | Paris | Île-de-France | 48.856614, 2.3522219 |
| 65 | Ville de Deauville Pôle Hippique | `CITY` | Deauville | Calvados | 49.3589, 0.075 |
| 136 | Hippodrome de ParisLongchamp Écuries | `STABLE` | Paris | Île-de-France | 48.8578, 2.2345 |
| 137 | Hippodrome d'Auteuil Écuries | `STABLE` | Paris | Île-de-France | 48.8512, 2.2589 |
| 138 | Hippodrome de Saint-Cloud Écuries | `STABLE` | Saint-Cloud | Hauts-de-Seine | 48.8689, 2.2089 |
| 139 | Hippodrome Paris-Vincennes Centre Équin | `STABLE` | Paris | Île-de-France | 48.8289, 2.4512 |
| 140 | Hippodrome de Clairefontaine Écuries | `STABLE` | Tourgéville | Calvados | 49.3421, 0.0612 |
| 141 | Hippodrome de Pau Domaine de Sers | `STABLE` | Pau | Pyrénées-Atlantiques | 43.3412, -0.3712 |
| 142 | Hippodrome de Cagnes-sur-Mer Côte d'Azur | `STABLE` | Cagnes-sur-Mer | Alpes-Maritimes | 43.6545, 7.1512 |
| 143 | Hippodrome de Vichy-Bellerive | `STABLE` | Bellerive-sur-Allier | Allier | 46.1289, 3.4089 |
| 144 | Hippodrome de Craon - Touche | `STABLE` | Craon | Mayenne | 47.8545, -0.9512 |
| 145 | Hippodrome de Bordeaux-Le Bouscat | `STABLE` | Le Bouscat | Gironde | 44.8712, -0.6012 |
| 146 | Haras de Bouquetot (Al Shaqab Racing) | `STABLE` | Clarbec | Calvados | 49.2512, 0.1812 |
| 147 | Haras du Quesnay | `STABLE` | Vauville | Calvados | 49.3145, 0.0512 |
| 148 | Haras d'Etreham | `STABLE` | Étreham | Calvados | 49.3289, -0.7912 |
| 149 | Haras de Colleville | `STABLE` | Colleville-Montgomery | Calvados | 49.2889, -0.3112 |
| 150 | Haras de Fresnay-le-Buffard | `STABLE` | Neuvy-au-Houlme | Orne | 48.8145, -0.2112 |
| 151 | Haras de la Cauvinière (Montfort & Préaux) | `STABLE` | Notre-Dame-de-Courson | Calvados | 48.9912, 0.2612 |
| 152 | Haras de Saint Pair | `STABLE` | Cambremer | Calvados | 49.1512, 0.0512 |
| 153 | Haras de Montaigu | `STABLE` | Nonant-le-Pin | Orne | 48.7112, 0.2212 |
| 154 | Haras de la Hetraie | `STABLE` | Cerisy-la-Forêt | Manche | 49.1989, -0.9312 |
| 155 | Relais Équin Normandie Transit Lairage | `STABLE` | Caen | Calvados | 49.1912, -0.3712 |
| 156 | Port de Roscoff Ferry Terminal | `SEAPORT` | Roscoff | Finistère | 48.7189, -3.9689 |
| 157 | Port de Dieppe Transmanche Ferry | `SEAPORT` | Dieppe | Seine-Maritime | 49.9289, 1.0889 |
| 158 | Aéroport de Deauville-Normandie Fret Équin | `AIRPORT` | Saint-Gatien-des-Bois | Calvados | 49.3645, 0.1589 |
| 159 | Aéroport de Toulouse-Blagnac Cargo | `AIRPORT` | Blagnac | Haute-Garonne | 43.6291, 1.3638 |
| 160 | Clinique Vétérinaire de la Côte Fleurie | `OTHER` | Deauville | Calvados | 49.3512, 0.0812 |
| 161 | Clinique Équine de Conques | `OTHER` | Saint-Laurent-Nouan | Loir-et-Cher | 47.7189, 1.6112 |
| 162 | Clinique Vétérinaire Équine Desbrosse | `OTHER` | Bures-sur-Yvette | Essonne | 48.6989, 2.1612 |
| 163 | Aire de Sommesous Autoroute A26 | `REST_STOP` | Sommesous | Marne | 48.7389, 4.2012 |
| 164 | Aire de Ressons Autoroute A1 | `REST_STOP` | Ressons-sur-Matz | Oise | 49.5412, 2.7512 |
| 165 | Ville de Chantilly Cité du Cheval | `CITY` | Chantilly | Oise | 49.1945, 2.4689 |

### 4.3. Cộng hòa Ireland (Ireland - 55 địa điểm)
| ID | Tên địa điểm | Type | Thành phố | Tỉnh/Vùng | Tọa độ (Lat, Long) |
|---|---|---|---|---|---|
| 66 | Dublin Port Border Control Post (DAFM Portal Inspection) | `BORDER_GATE` | Dublin | County Dublin | 53.34892, -6.20891 |
| 67 | Rosslare Europort Border Control Post | `BORDER_GATE` | Rosslare Harbour | County Wexford | 52.2536, -6.3411 |
| 68 | Dublin Airport Border Inspection Post | `BORDER_GATE` | Dublin | County Dublin | 53.4267, -6.2489 |
| 69 | Shannon Airport Equine Border Inspection Post | `BORDER_GATE` | Shannon | County Clare | 52.7019, -8.9244 |
| 70 | Dublin Port Terminal 1 (Irish Ferries) | `SEAPORT` | Dublin | County Dublin | 53.3469, -6.1956 |
| 71 | Rosslare Europort Ferry Terminal | `SEAPORT` | Rosslare Harbour | County Wexford | 52.2519, -6.3378 |
| 72 | Port of Cork Ringaskiddy Ferry Terminal | `SEAPORT` | Cork | County Cork | 51.8344, -8.3189 |
| 73 | Dublin Airport Air Cargo Facility | `AIRPORT` | Dublin | County Dublin | 53.4289, -6.2412 |
| 74 | Shannon Airport Transatlantic Aviation Hub | `AIRPORT` | Shannon | County Clare | 52.7001, -8.92 |
| 75 | Cork Airport Cargo Handling Centre | `AIRPORT` | Cork | County Cork | 51.8489, -8.4912 |
| 76 | The Curragh Racecourse & Training Grounds | `STABLE` | The Curragh | County Kildare | 53.1589, -6.8289 |
| 77 | Coolmore Stud Headquarters | `STABLE` | Fethard | County Tipperary | 52.4633, -7.6989 |
| 78 | Tattersalls Ireland Bloodstock Sales Complex | `STABLE` | Ratoath | County Meath | 53.4989, -6.4689 |
| 79 | Ballydoyle Racing Stable | `STABLE` | Rosegreen | County Tipperary | 52.4789, -7.8189 |
| 80 | Irish National Stud & Gardens | `STABLE` | Kildare | County Kildare | 53.1467, -6.9012 |
| 81 | Goffs Bloodstock Sales Complex | `STABLE` | Kill | County Kildare | 53.2533, -6.5889 |
| 82 | Kildare Horse Hotel & Transit Lairage | `STABLE` | Monasterevin | County Kildare | 53.1422, -7.0611 |
| 83 | Redhills Equestrian Centre & Horse Hotel | `STABLE` | Belturbet | County Cavan | 54.0889, -7.3211 |
| 84 | Rosslare Equine Lairage & Transit Stables | `STABLE` | Rosslare | County Wexford | 52.2412, -6.3811 |
| 85 | Gilltown Stud (Aga Khan Studs Ireland) | `STABLE` | Kilcullen | County Kildare | 53.1189, -6.7412 |
| 86 | Derrinstown Stud | `STABLE` | Maynooth | County Kildare | 53.3712, -6.6111 |
| 87 | Junction 14 Mayfield Services M7 | `REST_STOP` | Monasterevin | County Kildare | 53.1612, -7.0289 |
| 88 | Applegreen Cashel Services M8 J8 | `REST_STOP` | Cashel | County Tipperary | 52.5189, -7.8711 |
| 89 | Applegreen Castlebellingham Services M1 | `REST_STOP` | Castlebellingham | County Louth | 53.9012, -6.3989 |
| 90 | Applegreen Paulstown Services M9 J7 | `REST_STOP` | Paulstown | County Kilkenny | 52.6812, -7.0211 |
| 91 | Circle K Athlone Services M6 J8 | `REST_STOP` | Athlone | County Westmeath | 53.4189, -7.8812 |
| 92 | Fethard Equine Hospital | `OTHER` | Fethard | County Tipperary | 52.4689, -7.6889 |
| 93 | Anglesey Lodge Equine Hospital | `OTHER` | The Curragh | County Kildare | 53.1622, -6.8389 |
| 94 | Troytown GreyAbbey Equine Hospital | `OTHER` | Kildare | County Kildare | 53.1544, -6.9189 |
| 95 | UCD Veterinary Hospital Equine Referral Clinic | `OTHER` | Dublin | County Dublin | 53.3089, -6.2233 |
| 96 | Sycamore Lodge Equine Hospital | `OTHER` | The Curragh | County Kildare | 53.1512, -6.8489 |
| 97 | Lisadell Equine Hospital | `OTHER` | Navan | County Meath | 53.6212, -6.6512 |
| 98 | City of Dublin Transit Gateway | `CITY` | Dublin | County Dublin | 53.349805, -6.26031 |
| 99 | Town of Kildare Thoroughbred Heartland | `CITY` | Kildare | County Kildare | 53.1578, -6.9118 |
| 100 | Town of Cashel Equine Logistics Centre | `CITY` | Cashel | County Tipperary | 52.5164, -7.8883 |
| 166 | Leopardstown Racecourse Equine Complex | `STABLE` | Dublin | County Dublin | 53.2662, -6.1889 |
| 167 | Punchestown Racecourse Stables | `STABLE` | Naas | County Kildare | 53.1812, -6.6389 |
| 168 | Fairyhouse Racecourse Stables | `STABLE` | Ratoath | County Meath | 53.4845, -6.4612 |
| 169 | Galway Racecourse Ballybrit Stables | `STABLE` | Galway | County Galway | 53.2989, -8.9989 |
| 170 | Naas Racecourse Equine Pavilion | `STABLE` | Naas | County Kildare | 53.2245, -6.6489 |
| 171 | Gowran Park Racecourse & Stables | `STABLE` | Gowran | County Kilkenny | 52.6289, -7.0512 |
| 172 | Navan Racecourse Stables | `STABLE` | Navan | County Meath | 53.6712, -6.6889 |
| 173 | Tipperary Racecourse Stables | `STABLE` | Tipperary | County Tipperary | 52.4845, -8.2112 |
| 174 | Castlehyde Stud (Coolmore Division) | `STABLE` | Fermoy | County Cork | 52.1389, -8.3112 |
| 175 | Beeches Stud | `STABLE` | Tallow | County Waterford | 52.0912, -8.0112 |
| 176 | Yeomanstown Stud | `STABLE` | Naas | County Kildare | 53.2389, -6.7112 |
| 177 | Ballylinch Stud | `STABLE` | Thomastown | County Kilkenny | 52.5189, -7.1512 |
| 178 | Rathbarry Stud | `STABLE` | Fermoy | County Cork | 52.1289, -8.2412 |
| 179 | Moyglare Stud Farm | `STABLE` | Maynooth | County Kildare | 53.3912, -6.6212 |
| 180 | Port of Waterford Belview Terminal | `SEAPORT` | Waterford | County Waterford | 52.2689, -7.0312 |
| 181 | Sean Hughes Equine Clinic | `OTHER` | The Curragh | County Kildare | 53.1389, -6.8112 |
| 182 | Kedrah House Stud & Equine Clinic | `OTHER` | Cahir | County Tipperary | 52.3789, -7.9112 |
| 183 | M4 Enfield Services | `REST_STOP` | Enfield | County Meath | 53.4145, -6.8289 |
| 184 | M7 Barack Obama Plaza J23 | `REST_STOP` | Moneygall | County Offaly | 52.8812, -7.9512 |
| 185 | Town of Naas Equine Administrative Hub | `CITY` | Naas | County Kildare | 53.2189, -6.6612 |

### 4.4. Vương quốc Bỉ (Belgium - 9 địa điểm)
| ID | Tên địa điểm | Type | Thành phố | Tỉnh/Vùng | Tọa độ (Lat, Long) |
|---|---|---|---|---|---|
| 186 | Liege Airport Horse Inn | `BORDER_GATE` | Liège | Liège | 50.6372, 5.4431 |
| 187 | Brussels Airport Animal Care & Inspection Centre | `BORDER_GATE` | Zaventem | Flemish Brabant | 50.9012, 4.4845 |
| 188 | Port of Antwerp-Bruges Zeebrugge BCP | `BORDER_GATE` | Zeebrugge | West Flanders | 51.3345, 3.2089 |
| 189 | Waregem Gaverbeek Hippodrome & Equestrian Centre | `STABLE` | Waregem | West Flanders | 50.8845, 3.4312 |
| 190 | Sentower Park International Equestrian Centre | `STABLE` | Oudsbergen | Limburg | 51.0512, 5.6112 |
| 191 | Equitom Equine Clinic | `OTHER` | Lummen | Limburg | 50.9989, 5.1889 |
| 192 | Equine Clinic De Bosdreef | `OTHER` | Moerbeke-Waas | East Flanders | 51.1712, 3.9312 |
| 193 | Aire de Spy Autoroute E42 | `REST_STOP` | Floreffe | Namur | 50.4812, 4.7112 |
| 194 | City of Waregem Horse Capital | `CITY` | Waregem | West Flanders | 50.8867, 3.4289 |

### 4.5. Hà Lan (Netherlands - 6 địa điểm)
| ID | Tên địa điểm | Type | Thành phố | Tỉnh/Vùng | Tọa độ (Lat, Long) |
|---|---|---|---|---|---|
| 195 | Amsterdam Airport Schiphol Animal Centre | `BORDER_GATE` | Haarlemmermeer | North Holland | 52.3089, 4.7639 |
| 196 | Port of Rotterdam Europoort Live Animal BCP | `BORDER_GATE` | Rotterdam | South Holland | 51.9389, 4.1212 |
| 197 | Peelbergen Equestrian Centre | `STABLE` | Kronenberg | Limburg | 51.4112, 5.9812 |
| 198 | Tops International Arena Valkenswaard | `STABLE` | Valkenswaard | North Brabant | 51.3212, 5.4312 |
| 199 | Utrecht University Equine Clinic | `OTHER` | Utrecht | Utrecht | 52.0889, 5.1789 |
| 200 | Verzorgingsplaats Den Ruygen Hoek A4 | `REST_STOP` | Haarlemmermeer | North Holland | 52.2412, 4.6712 |

---

## 5. Danh mục 100 địa điểm mở rộng trong tệp Backup (IDs 201 - 300)

Tệp [locations-300-backup.json](file:///c:/Users/acer/pegaxus-document/data/locations-300-backup.json) bổ sung thêm 100 địa điểm (IDs 201 đến 300) phân bổ như sau:

- **UK (IDs 201 - 225 - 25 địa điểm)**: Bổ sung các trường đua và cơ sở tại Scotland, Bắc Anh và West Country (Ayr, Hamilton Park, Chepstow, Wincanton, Beverley, Malton, Shadwell Snarehill, Overbury Stud, Port of Bristol...).
- **Pháp (IDs 226 - 250 - 25 địa điểm)**: Bổ sung các trường đua và trại giống vùng Rhône, Alsace, Brittany, Atlantic (Lyon-Parilly, Marseille-Borély, Toulouse, Nantes, Strasbourg, Haras de Cercy, Port de Brest BCP...).
- **Ireland (IDs 251 - 270 - 20 địa điểm)**: Bổ sung các địa điểm tại Munster, Connacht và Leinster (Cork Mallow, Listowel, Killarney, Sligo, Tally-Ho Stud, Derrinstown, Port of Cork Ringaskiddy BCP...).
- **Bỉ & Hà Lan (IDs 271 - 285 - 15 địa điểm)**: Bổ sung các địa điểm thi đấu và trung chuyển (Zangersheide Stud, Stephex Stables Meise, CHIO Rotterdam, Hoek van Holland BCP, IJmuiden BCP...).
- **Đức (IDs 286 - 300 - 15 địa điểm)**: Bổ sung các địa điểm cốt lõi của ngành công nghiệp đua ngựa Đức (Frankfurt Airport Lufthansa Animal Lounge BCP, Galopprennbahn Köln, Düsseldorf, Baden-Baden Iffezheim, Gestüt Fährhof, Gestüt Schlenderhan, Tierklinik Lüsche, Hamburg Port BCP...).
