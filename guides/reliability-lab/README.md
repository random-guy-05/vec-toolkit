# VEC Reliability Lab

20 experiments in 15 languages. Each lesson uses synthetic data and shows the expected output for seed 7. All editions share the same code.

Independent community project. No official affiliation or endorsement.

## Setup

Use Python 3.10 or later. Run these commands once, then run each lesson from `guides/reliability-lab`.

```sh
git clone https://github.com/random-guy-05/vec-toolkit.git
cd vec-toolkit/guides/reliability-lab
python3 -m venv .venv
# Windows: .venv\Scripts\activate
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 tools/experiments.py --lesson 01 --seed 7
```

## Editions

### العربية

تستخدم هذه التجربة بيانات اصطناعية لشرح مشكلة في نمذجة تنبؤات الخلية المفردة والبيانات المكانية أو تقييمها. لا تقرأ بيانات المسابقة، ولا تحسب درجة رسمية، ولا تتنبأ بنتائج عينات مخفية. وهي مادة تعليمية مستقلة وليست موردا رسميا.

أنشئ بيئة جديدة، واستنسخ المستودع، وثبّت المكتبة المحددة. نفّذ الأمر من المجلد الرئيسي للمستودع. اقرأ النتيجة قبل تعديل الشيفرة. الأوامر ومفاتيح JSON معرّفات برمجية مشتركة بين النسخ، ولذلك تبقى كما هي.

- [01. متى لا يمكن استعادة عدد الجزيئات من التعبير المطبّع](resources/ar/01-count-recovery.md)
- [02. التقريب العشوائي للأعداد الكسرية](resources/ar/02-fractional-rounding.md)
- [03. انحياز قص الإزاحة الجمعية عند الصفر](resources/ar/03-clipping-bias.md)
- [04. تنشيط الأصفار المتعادلة بدعم مكاني](resources/ar/04-zero-tie-activation.md)
- [05. ترتيب التطبيع والمزج يغيّر النتيجة](resources/ar/05-normalization-order.md)
- [06. زيادة النسبة لا تعني نمو المجموعة](resources/ar/06-field-of-view-composition.md)
- [07. قد يكون تقدير MMD غير المنحاز سالبا](resources/ar/07-negative-unbiased-mmd.md)
- [08. عدد الجيران الثابت ليس مقياسا فيزيائيا ثابتا](resources/ar/08-fixed-knn-scale.md)
- [09. القيم الذاتية المتقاربة تجعل محاور PCA غير مستقرة](resources/ar/09-pca-eigenvalue-gap.md)
- [10. المحاذاة بالدوران تحتاج قيدا على المحدد](resources/ar/10-proper-rotation.md)
- [11. قانونا نمو يعطيان نقطتي منتصف مختلفتين](resources/ar/11-growth-law.md)
- [12. الاقتصاص يغيّر نصف قطر RMS دون نمو بيولوجي](resources/ar/12-crop-rms.md)
- [13. التغير المشترك ليس بالضرورة أثرا تقنيا](resources/ar/13-common-shift-confounding.md)
- [14. قد يعكس التحقق المحلي الترتيب الرسمي](resources/ar/14-proxy-rank-reversal.md)
- [15. تقسيم الخلايا قد يشترك في جميع العينات البيولوجية](resources/ar/15-specimen-holdout.md)
- [16. كثرة المتغيرات ليست كثرة عائلات الطرق](resources/ar/16-method-family-dependence.md)
- [17. قد يرتفع كل نوع بينما ينخفض المتوسط الإجمالي](resources/ar/17-composition-simpson.md)
- [18. التساوي الدلالي يختلف عن ترتيب الذاكرة](resources/ar/18-semantic-array-hash.md)
- [19. الجين غير المقاس ليس صفرا مقاسا](resources/ar/19-unmeasured-is-not-zero.md)
- [20. البنية بين الجينات والبنية المكانية سؤالان مختلفان](resources/ar/20-gene-versus-spatial-structure.md)

### Deutsch

Dieses Experiment erklärt anhand synthetischer Daten ein Problem bei der Modellierung oder Bewertung von Einzelzell- und räumlichen Vorhersagen. Es liest keine Wettbewerbsdaten, berechnet keinen offiziellen Score und sagt keine Ergebnisse verborgener Proben voraus.

Erstellen Sie eine neue Umgebung, klonen Sie das Repository und installieren Sie die angegebene Abhängigkeit. Führen Sie den Befehl im Hauptverzeichnis aus. Lesen Sie zuerst die unveränderte Ausgabe. Befehle und JSON-Schlüssel sind in allen Sprachausgaben dieselben Code-Bezeichner.

- [01. Wann normalisierte Expression Molekülzahlen nicht bestimmt](resources/de/01-count-recovery.md)
- [02. Stochastisches Runden gebrochener Zählwerte](resources/de/02-fractional-rounding.md)
- [03. Verzerrung durch Abschneiden additiver Verschiebungen](resources/de/03-clipping-bias.md)
- [04. Räumlich gestützte Aktivierung gleicher Nullwerte](resources/de/04-zero-tie-activation.md)
- [05. Normalisierung und zeitliche Mischung sind nicht vertauschbar](resources/de/05-normalization-order.md)
- [06. Ein größerer Anteil beweist kein Populationswachstum](resources/de/06-field-of-view-composition.md)
- [07. Eine unverzerrte MMD-Schätzung darf negativ sein](resources/de/07-negative-unbiased-mmd.md)
- [08. Eine feste Nachbarzahl hat keine feste räumliche Skala](resources/de/08-fixed-knn-scale.md)
- [09. Nahe Eigenwerte machen einzelne PCA-Achsen instabil](resources/de/09-pca-eigenvalue-gap.md)
- [10. Rotationsanpassung braucht eine Determinantenbedingung](resources/de/10-proper-rotation.md)
- [11. Zwei Wachstumsgesetze liefern zwei Mittelpunkte](resources/de/11-growth-law.md)
- [12. Beschneiden verändert RMS ohne biologisches Wachstum](resources/de/12-crop-rms.md)
- [13. Eine gemeinsame Änderung ist nicht automatisch technisch](resources/de/13-common-shift-confounding.md)
- [14. Lokale Validierung kann offizielle Rangfolgen umkehren](resources/de/14-proxy-rank-reversal.md)
- [15. Eine Zellaufteilung kann alle biologischen Proben teilen](resources/de/15-specimen-holdout.md)
- [16. Viele Varianten sind nicht viele Methodenfamilien](resources/de/16-method-family-dependence.md)
- [17. Jeder Zelltyp kann steigen, während das Gesamtmittel fällt](resources/de/17-composition-simpson.md)
- [18. Semantische Gleichheit und Speicherlayout sind verschieden](resources/de/18-semantic-array-hash.md)
- [19. Ein ungemessenes Gen ist keine gemessene Null](resources/de/19-unmeasured-is-not-zero.md)
- [20. Gen-Gen-Struktur und räumliche Struktur sind verschiedene Fragen](resources/de/20-gene-versus-spatial-structure.md)

### English

This is a small, synthetic experiment for participants who build single-cell or spatial predictions. It explains a modeling or evaluation failure without reading challenge data. It is an independent teaching resource, not an official scorer or a prediction of a leaderboard score.

Use a fresh environment. Clone the repository, install the stated dependency, and run this lesson from `guides/reliability-lab/`. Read the output before changing anything. The JSON keys are literal code identifiers shared across language editions.

- [01. When normalized expression cannot recover molecule counts](resources/en/01-count-recovery.md)
- [02. Stochastic rounding without systematic molecule loss](resources/en/02-fractional-rounding.md)
- [03. Why clipping an additive expression shift changes its mean](resources/en/03-clipping-bias.md)
- [04. Spatial support when zero-expression ranks are tied](resources/en/04-zero-tie-activation.md)
- [05. Normalization and temporal mixing do not commute](resources/en/05-normalization-order.md)
- [06. A changed observed fraction need not mean population growth](resources/en/06-field-of-view-composition.md)
- [07. A negative unbiased MMD estimate can be valid](resources/en/07-negative-unbiased-mmd.md)
- [08. A fixed neighbour count changes physical scale with density](resources/en/08-fixed-knn-scale.md)
- [09. Nearly tied eigenvalues make PCA directions unstable](resources/en/09-pca-eigenvalue-gap.md)
- [10. Rotation alignment needs a determinant constraint](resources/en/10-proper-rotation.md)
- [11. Linear radius and constant log growth imply different midpoints](resources/en/11-growth-law.md)
- [12. Cropping can change RMS radius without biological growth](resources/en/12-crop-rms.md)
- [13. A common cross-type shift is not automatically technical](resources/en/13-common-shift-confounding.md)
- [14. A local validation board can reverse official method rankings](resources/en/14-proxy-rank-reversal.md)
- [15. Cell-level splits can share every biological specimen](resources/en/15-specimen-holdout.md)
- [16. Many hyperparameter variants are not independent method families](resources/en/16-method-family-dependence.md)
- [17. Every type can increase while aggregate expression decreases](resources/en/17-composition-simpson.md)
- [18. Semantic equality and storage layout are different checks](resources/en/18-semantic-array-hash.md)
- [19. An unmeasured gene is different from a measured zero](resources/en/19-unmeasured-is-not-zero.md)
- [20. Gene-gene structure and spatial structure answer different questions](resources/en/20-gene-versus-spatial-structure.md)

### Español

Este ejercicio utiliza datos sintéticos para estudiar un fallo concreto del modelado o de la evaluación de datos unicelulares y espaciales. No necesita datos del concurso, no calcula una puntuación oficial y no predice resultados de muestras ocultas.

Cree un entorno nuevo, clone el repositorio e instale la dependencia indicada. Ejecute el comando desde la raíz del repositorio. Lea primero el resultado sin modificar el código. Las claves JSON y los comandos son identificadores literales compartidos por todas las ediciones.

- [01. Cuándo no se pueden recuperar moléculas de la expresión normalizada](resources/es/01-count-recovery.md)
- [02. Redondeo estocástico de recuentos fraccionarios](resources/es/02-fractional-rounding.md)
- [03. El sesgo al recortar un desplazamiento aditivo](resources/es/03-clipping-bias.md)
- [04. Activación espacial de ceros empatados](resources/es/04-zero-tie-activation.md)
- [05. Normalizar y mezclar no son operaciones conmutativas](resources/es/05-normalization-order.md)
- [06. Una fracción mayor no implica crecimiento de la población](resources/es/06-field-of-view-composition.md)
- [07. Una estimación insesgada de MMD puede ser negativa](resources/es/07-negative-unbiased-mmd.md)
- [08. Un número fijo de vecinos cambia de escala física](resources/es/08-fixed-knn-scale.md)
- [09. Autovalores casi iguales y direcciones PCA inestables](resources/es/09-pca-eigenvalue-gap.md)
- [10. El alineamiento por rotación necesita restringir el determinante](resources/es/10-proper-rotation.md)
- [11. Dos leyes de crecimiento, dos puntos medios](resources/es/11-growth-law.md)
- [12. Recortar cambia el radio RMS sin crecimiento biológico](resources/es/12-crop-rms.md)
- [13. Un cambio común entre tipos no es necesariamente técnico](resources/es/13-common-shift-confounding.md)
- [14. La validación local puede invertir la clasificación oficial](resources/es/14-proxy-rank-reversal.md)
- [15. Dividir células puede compartir todos los especímenes](resources/es/15-specimen-holdout.md)
- [16. Muchas variantes no equivalen a muchas familias de métodos](resources/es/16-method-family-dependence.md)
- [17. Todos los tipos pueden aumentar mientras baja la media global](resources/es/17-composition-simpson.md)
- [18. Igualdad semántica y disposición de almacenamiento](resources/es/18-semantic-array-hash.md)
- [19. Un gen no medido no equivale a un cero medido](resources/es/19-unmeasured-is-not-zero.md)
- [20. La estructura entre genes difiere de la estructura espacial](resources/es/20-gene-versus-spatial-structure.md)

### Français

Ce petit exercice utilise des données synthétiques pour expliquer un problème de modélisation ou d'évaluation des prédictions unicellulaires et spatiales. Il ne lit aucune donnée du concours et ne calcule ni score officiel ni prévision sur une cible cachée.

Créez un environnement neuf, clonez le dépôt et installez la dépendance indiquée. Lancez la commande depuis la racine du dépôt. Lisez d'abord le résultat sans modifier le code. Les commandes et les clés JSON sont des identifiants littéraux communs aux éditions.

- [01. Quand l'expression normalisée ne permet pas de retrouver les molécules](resources/fr/01-count-recovery.md)
- [02. Arrondir des comptes fractionnaires sans perte systématique](resources/fr/02-fractional-rounding.md)
- [03. Le biais créé par l'écrêtage d'un décalage additif](resources/fr/03-clipping-bias.md)
- [04. Départager les zéros avec un soutien spatial](resources/fr/04-zero-tie-activation.md)
- [05. Normalisation et mélange temporel ne commutent pas](resources/fr/05-normalization-order.md)
- [06. Une proportion plus grande ne prouve pas une croissance](resources/fr/06-field-of-view-composition.md)
- [07. Une estimation non biaisée de MMD peut être négative](resources/fr/07-negative-unbiased-mmd.md)
- [08. Un nombre fixe de voisins ne fixe pas une échelle physique](resources/fr/08-fixed-knn-scale.md)
- [09. Des valeurs propres proches déstabilisent les axes PCA](resources/fr/09-pca-eigenvalue-gap.md)
- [10. L'alignement par rotation doit contraindre le déterminant](resources/fr/10-proper-rotation.md)
- [11. Deux hypothèses de croissance donnent deux milieux](resources/fr/11-growth-law.md)
- [12. Le recadrage peut réduire le rayon RMS sans croissance](resources/fr/12-crop-rms.md)
- [13. Un changement partagé entre types n'est pas forcément technique](resources/fr/13-common-shift-confounding.md)
- [14. La validation locale peut inverser le classement officiel](resources/fr/14-proxy-rank-reversal.md)
- [15. Une séparation de cellules peut partager tous les spécimens](resources/fr/15-specimen-holdout.md)
- [16. De nombreuses variantes ne font pas de nombreuses familles](resources/fr/16-method-family-dependence.md)
- [17. Chaque type peut augmenter tandis que la moyenne globale baisse](resources/fr/17-composition-simpson.md)
- [18. Égalité sémantique et disposition mémoire sont distinctes](resources/fr/18-semantic-array-hash.md)
- [19. Un gène non mesuré n'est pas un zéro mesuré](resources/fr/19-unmeasured-is-not-zero.md)
- [20. La structure entre gènes diffère de la structure spatiale](resources/fr/20-gene-versus-spatial-structure.md)

### हिन्दी

यह अभ्यास कृत्रिम डेटा से एकल-कोशिका और स्थानिक पूर्वानुमान के मॉडल या मूल्यांकन की एक समस्या समझाता है। यह प्रतियोगिता का डेटा नहीं पढ़ता, आधिकारिक स्कोर नहीं निकालता और छिपे नमूनों के परिणाम नहीं बताता। यह स्वतंत्र शिक्षण सामग्री है।

नया परिवेश बनाएँ, रिपॉज़िटरी क्लोन करें और बताई गई निर्भरता स्थापित करें। आदेश रिपॉज़िटरी के मुख्य फ़ोल्डर से चलाएँ। पहले बिना बदलाव का परिणाम पढ़ें, फिर प्रयोग बदलें। आदेश और JSON कुंजियाँ सभी भाषा संस्करणों में समान कोड पहचानकर्ता हैं।

- [01. कब सामान्यीकृत अभिव्यक्ति से अणु संख्या वापस नहीं मिलती](resources/hi/01-count-recovery.md)
- [02. भिन्नात्मक गिनतियों का यादृच्छिक पूर्णांकन](resources/hi/02-fractional-rounding.md)
- [03. जोड़ने के बाद शून्य पर काटने से उत्पन्न पक्षपात](resources/hi/03-clipping-bias.md)
- [04. बराबर रैंक वाले शून्यों को स्थानिक समर्थन से सक्रिय करना](resources/hi/04-zero-tie-activation.md)
- [05. सामान्यीकरण और मिश्रण का क्रम बदलना समान नहीं](resources/hi/05-normalization-order.md)
- [06. अनुपात बढ़ना आबादी बढ़ने का प्रमाण नहीं](resources/hi/06-field-of-view-composition.md)
- [07. निष्पक्ष MMD अनुमान ऋणात्मक हो सकता है](resources/hi/07-negative-unbiased-mmd.md)
- [08. निश्चित पड़ोसी संख्या निश्चित भौतिक पैमाना नहीं](resources/hi/08-fixed-knn-scale.md)
- [09. पास-पास स्वमान PCA अक्षों को अस्थिर बनाते हैं](resources/hi/09-pca-eigenvalue-gap.md)
- [10. घूर्णन संरेखण में सारणिक की शर्त जरूरी है](resources/hi/10-proper-rotation.md)
- [11. वृद्धि के दो नियम अलग मध्यबिंदु देते हैं](resources/hi/11-growth-law.md)
- [12. काटने से जैविक वृद्धि बिना RMS त्रिज्या बदलती है](resources/hi/12-crop-rms.md)
- [13. सभी प्रकारों का साझा बदलाव जरूरी नहीं तकनीकी हो](resources/hi/13-common-shift-confounding.md)
- [14. स्थानीय सत्यापन आधिकारिक क्रम उलट सकता है](resources/hi/14-proxy-rank-reversal.md)
- [15. कोशिका विभाजन सभी जैविक नमूने साझा कर सकता है](resources/hi/15-specimen-holdout.md)
- [16. बहुत रूपांतर बहुत विधि-परिवार नहीं हैं](resources/hi/16-method-family-dependence.md)
- [17. हर प्रकार बढ़े फिर भी कुल औसत घट सकता है](resources/hi/17-composition-simpson.md)
- [18. अर्थगत समानता और मेमोरी विन्यास अलग जाँच हैं](resources/hi/18-semantic-array-hash.md)
- [19. न मापा गया जीन मापा हुआ शून्य नहीं है](resources/hi/19-unmeasured-is-not-zero.md)
- [20. जीनों के बीच संरचना और स्थानिक संरचना अलग प्रश्न हैं](resources/hi/20-gene-versus-spatial-structure.md)

### Bahasa Indonesia

Latihan ini memakai data sintetis untuk menjelaskan masalah pemodelan atau evaluasi prediksi sel tunggal dan spasial. Tidak membaca data kompetisi, menghitung skor resmi, atau memprediksi hasil sampel tersembunyi.

Buat lingkungan baru, klon repositori, dan pasang dependensi yang disebutkan. Jalankan perintah dari direktori utama repositori. Baca keluaran sebelum mengubah kode. Perintah dan kunci JSON adalah pengenal kode yang sama pada semua edisi.

- [01. Kapan ekspresi ternormalisasi tidak memulihkan jumlah molekul](resources/id/01-count-recovery.md)
- [02. Pembulatan stokastik untuk hitungan pecahan](resources/id/02-fractional-rounding.md)
- [03. Bias akibat memangkas pergeseran aditif pada nol](resources/id/03-clipping-bias.md)
- [04. Mengaktifkan nol yang seri dengan dukungan spasial](resources/id/04-zero-tie-activation.md)
- [05. Normalisasi dan pencampuran tidak dapat ditukar urutannya](resources/id/05-normalization-order.md)
- [06. Proporsi lebih besar bukan bukti pertumbuhan populasi](resources/id/06-field-of-view-composition.md)
- [07. Estimasi MMD tak bias boleh negatif](resources/id/07-negative-unbiased-mmd.md)
- [08. Jumlah tetangga tetap tidak berarti skala fisik tetap](resources/id/08-fixed-knn-scale.md)
- [09. Nilai eigen dekat membuat arah PCA tidak stabil](resources/id/09-pca-eigenvalue-gap.md)
- [10. Penyelarasan rotasi perlu batasan determinan](resources/id/10-proper-rotation.md)
- [11. Dua hukum pertumbuhan memberi dua titik tengah](resources/id/11-growth-law.md)
- [12. Pemotongan mengubah radius RMS tanpa pertumbuhan biologis](resources/id/12-crop-rms.md)
- [13. Pergeseran bersama tidak selalu bersifat teknis](resources/id/13-common-shift-confounding.md)
- [14. Validasi lokal dapat membalik peringkat resmi](resources/id/14-proxy-rank-reversal.md)
- [15. Pemisahan sel dapat berbagi semua spesimen](resources/id/15-specimen-holdout.md)
- [16. Banyak varian bukan banyak keluarga metode](resources/id/16-method-family-dependence.md)
- [17. Setiap tipe dapat naik sementara rerata gabungan turun](resources/id/17-composition-simpson.md)
- [18. Kesamaan semantik berbeda dari tata letak memori](resources/id/18-semantic-array-hash.md)
- [19. Gen tidak diukur bukan nol terukur](resources/id/19-unmeasured-is-not-zero.md)
- [20. Struktur antargen berbeda dari struktur spasial](resources/id/20-gene-versus-spatial-structure.md)

### Italiano

Questo esercizio usa dati sintetici per spiegare un problema di modellazione o valutazione di previsioni unicellulari e spaziali. Non legge dati della competizione, non calcola punteggi ufficiali e non prevede risultati su campioni nascosti.

Create un ambiente nuovo, clonate il repository e installate la dipendenza indicata. Eseguite il comando dalla radice del repository. Leggete prima il risultato senza modificare il codice. Comandi e chiavi JSON sono identificatori letterali condivisi dalle edizioni.

- [01. Quando l'espressione normalizzata non recupera le molecole](resources/it/01-count-recovery.md)
- [02. Arrotondamento stocastico dei conteggi frazionari](resources/it/02-fractional-rounding.md)
- [03. Il bias introdotto dal taglio a zero](resources/it/03-clipping-bias.md)
- [04. Attivare zeri a pari rango con supporto spaziale](resources/it/04-zero-tie-activation.md)
- [05. Normalizzazione e miscela non commutano](resources/it/05-normalization-order.md)
- [06. Una frazione maggiore non implica crescita](resources/it/06-field-of-view-composition.md)
- [07. Una stima non distorta di MMD può essere negativa](resources/it/07-negative-unbiased-mmd.md)
- [08. Un numero fisso di vicini cambia scala fisica](resources/it/08-fixed-knn-scale.md)
- [09. Autovalori vicini rendono instabili gli assi PCA](resources/it/09-pca-eigenvalue-gap.md)
- [10. L'allineamento per rotazione richiede un vincolo sul determinante](resources/it/10-proper-rotation.md)
- [11. Due leggi di crescita danno due punti medi](resources/it/11-growth-law.md)
- [12. Un ritaglio cambia RMS senza crescita biologica](resources/it/12-crop-rms.md)
- [13. Un cambiamento comune non è necessariamente tecnico](resources/it/13-common-shift-confounding.md)
- [14. La validazione locale può invertire la classifica ufficiale](resources/it/14-proxy-rank-reversal.md)
- [15. Separare cellule può condividere tutti gli esemplari](resources/it/15-specimen-holdout.md)
- [16. Molte varianti non equivalgono a molte famiglie](resources/it/16-method-family-dependence.md)
- [17. Ogni tipo può aumentare mentre la media complessiva cala](resources/it/17-composition-simpson.md)
- [18. Uguaglianza semantica e disposizione in memoria](resources/it/18-semantic-array-hash.md)
- [19. Un gene non misurato non è uno zero misurato](resources/it/19-unmeasured-is-not-zero.md)
- [20. Struttura tra geni e struttura spaziale sono diverse](resources/it/20-gene-versus-spatial-structure.md)

### 日本語

この教材は合成データを使い、単一細胞・空間予測のモデル化や評価における問題を一つずつ説明します。大会データを読み込まず、公式スコアや隠された試料の結果も予測しません。公式教材ではありません。

新しい環境を作り、リポジトリをクローンして指定の依存関係を導入してください。コマンドはリポジトリ直下で実行します。まず変更前の出力を読み、次に条件を変えます。コマンドと JSON のキーは各言語で共通のコード識別子です。

- [01. 正規化発現から分子数を復元できない場合](resources/ja/01-count-recovery.md)
- [02. 小数カウントを確率的に丸める](resources/ja/02-fractional-rounding.md)
- [03. 加算後にゼロで切ると平均に偏りが生じる](resources/ja/03-clipping-bias.md)
- [04. 同順位のゼロを空間的な支持で活性化する](resources/ja/04-zero-tie-activation.md)
- [05. 正規化と時間的な混合は交換できない](resources/ja/05-normalization-order.md)
- [06. 割合の増加は集団の成長を意味しない](resources/ja/06-field-of-view-composition.md)
- [07. 不偏 MMD 推定値が負になる理由](resources/ja/07-negative-unbiased-mmd.md)
- [08. 固定した近傍数は物理的な範囲を固定しない](resources/ja/08-fixed-knn-scale.md)
- [09. 近い固有値は PCA の軸を不安定にする](resources/ja/09-pca-eigenvalue-gap.md)
- [10. 回転による位置合わせには行列式の制約が必要](resources/ja/10-proper-rotation.md)
- [11. 二つの成長則が異なる中点を与える](resources/ja/11-growth-law.md)
- [12. 切り出しは生物的成長なしに RMS 半径を変える](resources/ja/12-crop-rms.md)
- [13. 種類間の共通変化は必ずしも技術的ではない](resources/ja/13-common-shift-confounding.md)
- [14. 局所検証が公式の順位を逆転させる場合](resources/ja/14-proxy-rank-reversal.md)
- [15. 細胞分割では全ての生物試料が共有され得る](resources/ja/15-specimen-holdout.md)
- [16. 多数の変種は多数の手法群ではない](resources/ja/16-method-family-dependence.md)
- [17. 全種類が増加しても全体平均は低下し得る](resources/ja/17-composition-simpson.md)
- [18. 意味上の等しさとメモリ配置は別の確認事項](resources/ja/18-semantic-array-hash.md)
- [19. 未測定の遺伝子は測定されたゼロではない](resources/ja/19-unmeasured-is-not-zero.md)
- [20. 遺伝子間構造と空間構造は別の問いに答える](resources/ja/20-gene-versus-spatial-structure.md)

### 한국어

이 실습은 합성 데이터로 단일세포 및 공간 예측의 모델링·평가 문제를 설명합니다. 대회 데이터를 읽지 않고 공식 점수를 계산하거나 숨겨진 표본의 결과를 예측하지도 않습니다. 주최 측의 공식 교재가 아닙니다.

새 환경을 만들고 저장소를 복제한 뒤 지정된 의존성을 설치하세요. 저장소 최상위 디렉터리에서 명령을 실행합니다. 먼저 코드를 바꾸지 않은 출력을 읽고, 이후 조건을 바꾸세요. 명령과 JSON 키는 모든 언어판이 공유하는 코드 식별자입니다.

- [01. 정규화 발현으로 분자 수를 복원할 수 없는 경우](resources/ko/01-count-recovery.md)
- [02. 분수 계수의 확률적 반올림](resources/ko/02-fractional-rounding.md)
- [03. 가산 이동을 영에서 자르면 생기는 편향](resources/ko/03-clipping-bias.md)
- [04. 동률인 영을 공간적 근거로 활성화하기](resources/ko/04-zero-tie-activation.md)
- [05. 정규화와 시간적 혼합은 순서를 바꿀 수 없다](resources/ko/05-normalization-order.md)
- [06. 비율 증가는 집단 성장을 증명하지 않는다](resources/ko/06-field-of-view-composition.md)
- [07. 불편 MMD 추정값이 음수일 수 있는 이유](resources/ko/07-negative-unbiased-mmd.md)
- [08. 고정된 이웃 수는 물리적 범위를 고정하지 않는다](resources/ko/08-fixed-knn-scale.md)
- [09. 가까운 고유값은 PCA 축을 불안정하게 만든다](resources/ko/09-pca-eigenvalue-gap.md)
- [10. 회전 정렬에는 행렬식 제약이 필요하다](resources/ko/10-proper-rotation.md)
- [11. 두 성장 법칙은 다른 중간값을 준다](resources/ko/11-growth-law.md)
- [12. 자르기는 생물학적 성장 없이 RMS 반지름을 바꾼다](resources/ko/12-crop-rms.md)
- [13. 유형 간 공통 변화가 반드시 기술적이지는 않다](resources/ko/13-common-shift-confounding.md)
- [14. 국소 검증은 공식 방법 순위를 뒤집을 수 있다](resources/ko/14-proxy-rank-reversal.md)
- [15. 세포 분할은 모든 생물학적 표본을 공유할 수 있다](resources/ko/15-specimen-holdout.md)
- [16. 많은 변형은 많은 방법 계열이 아니다](resources/ko/16-method-family-dependence.md)
- [17. 모든 유형의 평균이 올라가도 전체 평균은 내려갈 수 있다](resources/ko/17-composition-simpson.md)
- [18. 의미적 동일성과 메모리 배치는 별개의 확인이다](resources/ko/18-semantic-array-hash.md)
- [19. 측정하지 않은 유전자는 측정된 영이 아니다](resources/ko/19-unmeasured-is-not-zero.md)
- [20. 유전자 간 구조와 공간 구조는 서로 다른 질문이다](resources/ko/20-gene-versus-spatial-structure.md)

### Português brasileiro

Este exercício usa dados sintéticos para explicar uma falha de modelagem ou avaliação de previsões unicelulares e espaciais. Não lê dados do desafio, não calcula pontuação oficial e não prevê resultados de amostras ocultas.

Crie um ambiente novo, clone o repositório e instale a dependência indicada. Execute o comando na raiz do repositório. Leia primeiro o resultado sem alterar o código. Comandos e chaves JSON são identificadores literais compartilhados pelas edições.

- [01. Quando a expressão normalizada não recupera moléculas](resources/pt/01-count-recovery.md)
- [02. Arredondamento aleatório de contagens fracionárias](resources/pt/02-fractional-rounding.md)
- [03. O viés de limitar deslocamentos aditivos a zero](resources/pt/03-clipping-bias.md)
- [04. Ativar zeros empatados com apoio espacial](resources/pt/04-zero-tie-activation.md)
- [05. Normalização e mistura não comutam](resources/pt/05-normalization-order.md)
- [06. Maior proporção não significa maior população](resources/pt/06-field-of-view-composition.md)
- [07. Uma estimativa não viesada de MMD pode ser negativa](resources/pt/07-negative-unbiased-mmd.md)
- [08. Um número fixo de vizinhos muda de escala física](resources/pt/08-fixed-knn-scale.md)
- [09. Autovalores próximos desestabilizam direções PCA](resources/pt/09-pca-eigenvalue-gap.md)
- [10. Alinhar por rotação exige restringir o determinante](resources/pt/10-proper-rotation.md)
- [11. Duas leis de crescimento produzem dois pontos médios](resources/pt/11-growth-law.md)
- [12. Recortar reduz RMS sem crescimento biológico](resources/pt/12-crop-rms.md)
- [13. Uma mudança comum não é necessariamente técnica](resources/pt/13-common-shift-confounding.md)
- [14. Uma validação local pode inverter a classificação oficial](resources/pt/14-proxy-rank-reversal.md)
- [15. Separar células pode compartilhar todos os espécimes](resources/pt/15-specimen-holdout.md)
- [16. Muitas variantes não equivalem a muitas famílias](resources/pt/16-method-family-dependence.md)
- [17. Todos os tipos podem aumentar enquanto a média cai](resources/pt/17-composition-simpson.md)
- [18. Igualdade semântica e disposição na memória](resources/pt/18-semantic-array-hash.md)
- [19. Gene não medido não é zero medido](resources/pt/19-unmeasured-is-not-zero.md)
- [20. Estrutura entre genes e estrutura espacial são diferentes](resources/pt/20-gene-versus-spatial-structure.md)

### Русский

Упражнение на синтетических данных объясняет одну проблему моделирования или оценки предсказаний для отдельных клеток и пространственных данных. Оно не читает данные конкурса, не вычисляет официальный балл и не предсказывает результаты скрытых образцов.

Создайте новое окружение, клонируйте репозиторий и установите указанную зависимость. Выполните команду из корня репозитория. Сначала изучите вывод неизмененного кода. Команды и ключи JSON — общие для всех изданий идентификаторы кода.

- [01. Когда нормализованная экспрессия не восстанавливает число молекул](resources/ru/01-count-recovery.md)
- [02. Стохастическое округление дробных отсчетов](resources/ru/02-fractional-rounding.md)
- [03. Смещение из-за отсечения аддитивного сдвига у нуля](resources/ru/03-clipping-bias.md)
- [04. Активация равных нулей с пространственной поддержкой](resources/ru/04-zero-tie-activation.md)
- [05. Порядок нормализации и смешивания имеет значение](resources/ru/05-normalization-order.md)
- [06. Рост доли не доказывает рост популяции](resources/ru/06-field-of-view-composition.md)
- [07. Несмещенная оценка MMD может быть отрицательной](resources/ru/07-negative-unbiased-mmd.md)
- [08. Фиксированное число соседей не фиксирует физический масштаб](resources/ru/08-fixed-knn-scale.md)
- [09. Близкие собственные значения делают оси PCA неустойчивыми](resources/ru/09-pca-eigenvalue-gap.md)
- [10. Выравнивание вращением требует ограничения определителя](resources/ru/10-proper-rotation.md)
- [11. Два закона роста дают разные середины](resources/ru/11-growth-law.md)
- [12. Обрезка меняет RMS-радиус без биологического роста](resources/ru/12-crop-rms.md)
- [13. Общий сдвиг не обязательно технический](resources/ru/13-common-shift-confounding.md)
- [14. Локальная валидация может перевернуть официальный рейтинг](resources/ru/14-proxy-rank-reversal.md)
- [15. Разделение клеток может разделять все биологические образцы](resources/ru/15-specimen-holdout.md)
- [16. Много вариантов не означает много семейств методов](resources/ru/16-method-family-dependence.md)
- [17. Все типы могут расти, а общее среднее падать](resources/ru/17-composition-simpson.md)
- [18. Семантическое равенство отличается от раскладки памяти](resources/ru/18-semantic-array-hash.md)
- [19. Неизмеренный ген не равен измеренному нулю](resources/ru/19-unmeasured-is-not-zero.md)
- [20. Межгенная и пространственная структуры — разные вопросы](resources/ru/20-gene-versus-spatial-structure.md)

### Türkçe

Bu çalışma, tek hücreli ve uzamsal tahminlerdeki bir modelleme veya değerlendirme sorununu sentetik verilerle açıklar. Yarışma verilerini okumaz, resmî puan hesaplamaz ve gizli örnek sonuçlarını tahmin etmez.

Yeni bir ortam oluşturun, depoyu klonlayın ve belirtilen bağımlılığı kurun. Komutu depo kökünde çalıştırın. Önce kodu değiştirmeden çıktıyı okuyun. Komutlar ve JSON anahtarları bütün dil sürümlerinde ortak kod tanımlayıcılarıdır.

- [01. Normalize ifadeden molekül sayısı her zaman bulunamaz](resources/tr/01-count-recovery.md)
- [02. Kesirli sayımları yanlılık oluşturmadan yuvarlama](resources/tr/02-fractional-rounding.md)
- [03. Toplamsal kaydırmayı sıfırda kesmenin yanlılığı](resources/tr/03-clipping-bias.md)
- [04. Eşit sıfırları uzamsal destekle etkinleştirme](resources/tr/04-zero-tie-activation.md)
- [05. Normalizasyon ve karıştırmanın sırası önemlidir](resources/tr/05-normalization-order.md)
- [06. Daha büyük oran nüfus büyümesini kanıtlamaz](resources/tr/06-field-of-view-composition.md)
- [07. Yansız MMD tahmini negatif olabilir](resources/tr/07-negative-unbiased-mmd.md)
- [08. Sabit komşu sayısı sabit fiziksel ölçek değildir](resources/tr/08-fixed-knn-scale.md)
- [09. Yakın özdeğerler PCA eksenlerini kararsızlaştırır](resources/tr/09-pca-eigenvalue-gap.md)
- [10. Dönüşle hizalama determinant koşulu gerektirir](resources/tr/10-proper-rotation.md)
- [11. İki büyüme varsayımı iki orta nokta verir](resources/tr/11-growth-law.md)
- [12. Kırpma biyolojik büyüme olmadan RMS yarıçapını değiştirir](resources/tr/12-crop-rms.md)
- [13. Ortak bir değişim mutlaka teknik değildir](resources/tr/13-common-shift-confounding.md)
- [14. Yerel doğrulama resmî sıralamayı tersine çevirebilir](resources/tr/14-proxy-rank-reversal.md)
- [15. Hücre bölmesi bütün biyolojik örnekleri paylaşabilir](resources/tr/15-specimen-holdout.md)
- [16. Çok varyant çok yöntem ailesi demek değildir](resources/tr/16-method-family-dependence.md)
- [17. Her tür artarken toplam ortalama düşebilir](resources/tr/17-composition-simpson.md)
- [18. Anlamsal eşitlik ve bellek düzeni farklıdır](resources/tr/18-semantic-array-hash.md)
- [19. Ölçülmeyen gen ölçülmüş sıfır değildir](resources/tr/19-unmeasured-is-not-zero.md)
- [20. Genler arası yapı ve uzamsal yapı farklı sorulardır](resources/tr/20-gene-versus-spatial-structure.md)

### Tiếng Việt

Bài này dùng dữ liệu tổng hợp để giải thích một vấn đề mô hình hóa hoặc đánh giá dự đoán đơn bào và không gian. Không đọc dữ liệu cuộc thi, không tính điểm chính thức và không dự đoán kết quả của mẫu bị ẩn.

Tạo môi trường mới, sao chép kho mã và cài thư viện được chỉ định. Chạy lệnh từ thư mục gốc của kho. Đọc kết quả trước khi sửa mã. Lệnh và khóa JSON là định danh mã dùng chung giữa các phiên bản ngôn ngữ.

- [01. Khi biểu hiện chuẩn hóa không khôi phục được số phân tử](resources/vi/01-count-recovery.md)
- [02. Làm tròn ngẫu nhiên số đếm phân số](resources/vi/02-fractional-rounding.md)
- [03. Sai lệch khi chặn phép dịch cộng tại số không](resources/vi/03-clipping-bias.md)
- [04. Kích hoạt các số không đồng hạng bằng hỗ trợ không gian](resources/vi/04-zero-tie-activation.md)
- [05. Chuẩn hóa và trộn không đổi chỗ cho nhau](resources/vi/05-normalization-order.md)
- [06. Tỷ lệ tăng không chứng minh quần thể phát triển](resources/vi/06-field-of-view-composition.md)
- [07. Ước lượng MMD không chệch có thể âm](resources/vi/07-negative-unbiased-mmd.md)
- [08. Số láng giềng cố định không cố định thang vật lý](resources/vi/08-fixed-knn-scale.md)
- [09. Trị riêng gần nhau làm trục PCA không ổn định](resources/vi/09-pca-eigenvalue-gap.md)
- [10. Căn chỉnh bằng phép quay cần ràng buộc định thức](resources/vi/10-proper-rotation.md)
- [11. Hai luật tăng trưởng cho hai trung điểm](resources/vi/11-growth-law.md)
- [12. Cắt vùng làm đổi bán kính RMS mà không có tăng trưởng](resources/vi/12-crop-rms.md)
- [13. Biến đổi chung không nhất thiết là hiệu ứng kỹ thuật](resources/vi/13-common-shift-confounding.md)
- [14. Kiểm định cục bộ có thể đảo thứ hạng chính thức](resources/vi/14-proxy-rank-reversal.md)
- [15. Chia tế bào có thể dùng chung mọi mẫu sinh học](resources/vi/15-specimen-holdout.md)
- [16. Nhiều biến thể không bằng nhiều họ phương pháp](resources/vi/16-method-family-dependence.md)
- [17. Mọi loại tăng nhưng trung bình chung vẫn có thể giảm](resources/vi/17-composition-simpson.md)
- [18. Bằng nhau về nội dung khác với cách bố trí bộ nhớ](resources/vi/18-semantic-array-hash.md)
- [19. Gen chưa đo không phải số không đã đo](resources/vi/19-unmeasured-is-not-zero.md)
- [20. Cấu trúc giữa gen khác với cấu trúc không gian](resources/vi/20-gene-versus-spatial-structure.md)

### 简体中文

本练习用合成数据解释单细胞或空间预测中的一个建模与评估问题。不读取比赛数据，不计算官方分数，也不预测隐藏样本的结果。它是独立的教学材料，不代表主办方认可。

新建环境、克隆仓库并安装指定依赖。在仓库根目录执行命令。先阅读未修改代码的输出，再尝试扩展实验。命令和 JSON 键是各语言版本共用的代码标识符，不应翻译。

- [01. 为什么归一化表达不能总是恢复分子计数](resources/zh/01-count-recovery.md)
- [02. 对小数计数进行随机舍入](resources/zh/02-fractional-rounding.md)
- [03. 加性平移后截断为零产生的偏差](resources/zh/03-clipping-bias.md)
- [04. 利用空间支持打破零表达的秩并列](resources/zh/04-zero-tie-activation.md)
- [05. 归一化和时间混合不能交换顺序](resources/zh/05-normalization-order.md)
- [06. 比例上升不等于群体增长](resources/zh/06-field-of-view-composition.md)
- [07. 无偏 MMD 估计值为什么可以为负](resources/zh/07-negative-unbiased-mmd.md)
- [08. 固定邻居数量不等于固定物理尺度](resources/zh/08-fixed-knn-scale.md)
- [09. 接近的特征值会使 PCA 方向不稳定](resources/zh/09-pca-eigenvalue-gap.md)
- [10. 旋转配准需要约束行列式](resources/zh/10-proper-rotation.md)
- [11. 两种增长规律给出不同中点](resources/zh/11-growth-law.md)
- [12. 裁剪会在没有生物增长时改变 RMS 半径](resources/zh/12-crop-rms.md)
- [13. 跨类型的共同变化未必是技术效应](resources/zh/13-common-shift-confounding.md)
- [14. 局部验证可能反转官方方法排序](resources/zh/14-proxy-rank-reversal.md)
- [15. 按细胞划分可能共享全部生物样本](resources/zh/15-specimen-holdout.md)
- [16. 很多超参数变体不等于很多方法家族](resources/zh/16-method-family-dependence.md)
- [17. 各类型均值都上升时，总体均值仍可下降](resources/zh/17-composition-simpson.md)
- [18. 语义相等与内存布局是两种检查](resources/zh/18-semantic-array-hash.md)
- [19. 未测量的基因不等于测量为零](resources/zh/19-unmeasured-is-not-zero.md)
- [20. 基因间结构与空间结构回答不同问题](resources/zh/20-gene-versus-spatial-structure.md)

## Translation status

Translations are machine-assisted first editions. Their scientific examples are tested, but that does not establish linguistic correctness. No native-speaker review is claimed. Corrections are welcome through issues or pull requests. English is the canonical factual source; literal commands, JSON identifiers and mathematical values stay unchanged.

## Reproduce and inspect

```sh
python3 tools/experiments.py --all --out examples/your_results.json
python3 -m unittest discover -s tests -v
```

The catalog records the topic, edition, shared-code relationship and content digest for every resource. Seed 7 outputs are saved in `examples/expected_seed7.json`. Numeric random results may differ across NumPy releases; mathematical assertions are the primary checks. See `SOURCES.md` for related work, scope, and primary documentation. MIT licensed.
