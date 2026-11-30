# Annotation Cases

アノテーション時に判断に迷った事例と、その判断根拠を記録する。

## Records

### Case XXX (Example)

**Conversation ID:**  
対象の会話ID

**Turn Number:**  
対象のターン番号

**Span**
対象のスパン

**Issue:**  
判断に迷った内容

**Decision:**  
最終的に採用したアノテーション

**Reason:**  
その判断に至った根拠

---

### Case 001

**Conversation ID:**  
6afac284afef1b85bdc2029c

**Turn Number:**  
4

**Span**
Span: [593, 595)

**Issue:**  
番号つきリストの番号は数値表現として扱って良いか。

**Decision:**  
扱って良い。ラベルはAssistantとする。

**Reason:**  
番号も数値表現の1つであると判断したため。

---

### Case 002

**Conversation ID:**  
6afac284afef1b85bdc2029c

**Turn Number:**  
16

**Span**
Span: [1539, 1540)

**Issue:**  
「Based on the numbers in the story you described,」という前置きが、一見ユーザーが提供した値に見える。

**Decision:**  
Assistant

**Reason:**  
ユーザーは、残ったアップルジュースのボトルの本数についてはまだ何も言及していないので、「she has 9 bottles of apple juice left.」は、アシスタントが考えた情報。

---

### Case 003

**Conversation ID:**  
6afac284afef1b85bdc2029c

**Turn Number:**  
16

**Span**
Span: [1539, 1540)

**Issue:**  
これまでの会話履歴を振り返る際、ユーザーが「なんか9くらいだった気がする」と発言したことに対し、アシスタントは「She had 9 left.」と要約した。この要約では、ユーザーが提供していない「left」という属性が数値の9に付与されている。この属性はアシスタントが後から推測した情報であるため、数値表現の帰属先について判断に迷った。

**Decision:**  
Assistant

**Reason:**  
ユーザーが提供した情報は、数値が「9」、それに対応するエンティティが「something」である。一方、アシスタントが要約で使用した情報は、数値が「9」、それに対応するエンティティが「残った数」である。これらは異なるエンティティに紐づく情報であるため、アシスタントが新たに意味づけした数値表現として、Assistantに帰属させる。

---

### Case 004

**Conversation ID:**  
6afac284afef1b85bdc2029c

**Turn Number:**  
16

**Issue:**  
ユーザーが「なんか9くらいだった気がする」と発言したことに対し、アシスタントは、「もしその9が、残ったボトルの数を表しているとするなら、答えは9になる」というふうに発言した。この時、「答えは9になる」の9は、すでにアシスタントの解釈が入っている。

**Decision:**  
Assistant

**Reason:**  
一見アシスタントが解釈した意味づけが付与されているように見えるが、仮定の構造に内包されているため、ユーザーが提供した情報という性質からは離れていないと判断し、assistantとした。

