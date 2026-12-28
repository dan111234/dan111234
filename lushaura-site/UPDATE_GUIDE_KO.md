# LUSHAURA 사이트 고치는 법

사이트: https://lushaura-najeon.pages.dev (영어) · https://lushaura-najeon.pages.dev/ja/ (일본어)

## 가장 쉬운 방법: Claude 에게 말하기

이 저장소를 연 Claude Code 대화에서 아래처럼 말하면 됩니다.

- "미국 아마존 ASIN 이 나왔어. 매화 손거울은 B0XXXXXXXX 야. 넣고 다시 공개해 줘."
- "용 볼펜 메인 사진을 이 파일로 바꾸고 다시 공개해 줘."
- "홈 첫 문구를 이렇게 바꿔 줘. 일본어도 맞춰 줘."

## 직접 고칠 때: 처음 한 번만

1. [Node.js](https://nodejs.org) LTS 버전을 설치합니다.
2. 이 저장소의 `claude/modest-meitner-jspeks` 브랜치를 내려받고 터미널에서 `lushaura-site` 폴더를 엽니다.
3. `npm install` 을 실행합니다.
4. `npx wrangler login` 을 실행하면 브라우저가 열립니다. Cloudflare 에 로그인하고 허용을 누릅니다.

## 1. 미국 아마존 버튼 켜기

`src/data/products.ts` 에서 제품을 찾습니다(일본 ASIN 이나 `sku` 로 검색). 그 제품의

```
us: usSoon
```

을 아래처럼 바꿉니다. 따옴표 안에 미국 ASIN 을 넣습니다.

```
us: { asin: 'B0XXXXXXXX', status: 'live' }
```

그러면 그 제품의 "Coming soon to Amazon US" 가 사라지고 "View on Amazon US" 버튼이 나옵니다. 한 제품씩 따로 켤 수 있습니다.

## 2. 사진 바꾸기

- 제품 사진은 `src/assets/products` 에 있습니다. 어떤 원본이 어떤 파일이 됐는지는 `ASSETS.csv` 에 적혀 있습니다.
- 새 사진을 **같은 이름의 `.webp` 파일**로 덮어쓰면 끝입니다. 크기별 파일은 자동으로 만들어집니다.
- 제품 사진은 바탕이 투명한 파일입니다. 바탕이 있는 사진을 그대로 넣으면 네모가 보입니다.
- 크기 비교에 쓰는 사진(`mirror-ume`, `pen-ryu-upright`, `ssanghap-cho-front`, `meishi-jucho-front`, `cc-ryu`)을 바꾸면 비율도 다시 재야 하니 Claude 에게 맡기세요.

## 3. 문구 고치기

- 영어: `src/i18n/en.ts` · 일본어: `src/i18n/ja.ts`
- 따옴표 안의 글만 바꿉니다. 한쪽을 고치면 다른 언어도 같이 고칩니다.
- 제품 이름, 크기, 사진 설명은 `src/data/products.ts`, 문양의 뜻은 `src/data/motifs.ts` 에 있습니다.

## 4. 다시 공개하기

`lushaura-site` 폴더에서 한 줄만 실행합니다.

```
npm run deploy
```

사이트 만들기, 자동 검사, 공개를 차례로 합니다. 금지 표현이나 잘못된 링크가 있으면 검사에서 멈추고 이유를 보여 주며, 공개된 사이트는 그대로 남습니다. 1~3분 뒤 주소를 새로 고쳐 확인합니다.
