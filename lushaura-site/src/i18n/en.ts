import { CARD_CASE_MAX } from '../data/products.ts';
import type { UI } from './ui';

export const en: UI = {
  langName: 'English',
  otherLangName: '日本語',
  skip: 'Skip to content',
  nav: { shop: 'Shop', motifs: 'Motifs', gifts: 'Gifts', about: 'About', faq: 'Questions', privacy: 'Privacy', home: 'Home', menu: 'Menu', close: 'Close', main: 'Main', language: 'Language' },
  hint: { text: '日本語ページはこちら', close: '閉じる' },
  newTab: '(opens in a new tab)',
  breadcrumb: 'Breadcrumb',

  home: {
    title: 'LUSHAURA | Korean mother-of-pearl mirrors, pens and boxes',
    description: 'Compact mirrors, pens, jewelry boxes and card cases finished with najeon, Korean mother-of-pearl. Choose by motif and see each piece on Amazon.',
    h1: 'Shell that changes with the light.',
    lead: 'Mirrors, pens and small boxes finished with Korean mother-of-pearl. Tilt one and the colors move.',
    cta: 'Find your motif',
    cta2: 'See all pieces',
    heroAlt: 'Two black jewelry boxes, a round mirror, a card holder and a pen, all decorated with shell, in slanting sunlight',
    motifTitle: 'Every motif carries a wish',
    motifLead: 'Cranes for long life, peonies for good fortune. Choose the one you want to carry, or the one you want to give.',
    sizeTitle: 'How big are they, really?',
    sizeLead: 'All five shown at the same scale.',
    sizeRegion: 'Size comparison, scrolls sideways on small screens',
    sizeOpenNote: 'shown open',
    shellTitle: 'Real shell, no two alike',
    shellLead: 'Najeon is the Korean craft of decorating with thin pieces of shell. The color comes from the shell itself, so it shifts from pink to green to blue as the light moves.',
    shellHonest: 'On the compact mirrors and business card holders, the artwork is printed on the shell and sealed under a clear finish.',
    shellLink: 'About najeon and its care',
    shellAlt: 'Peony jewelry box in sunlight, with light catching a shell butterfly on the lid',
    giftTitle: 'A small gift with a meaning',
    giftLink: 'More gift ideas',
    giftAlt: 'A crane and flower pen in its black gift case beside a crane jewelry box',
    buyTitle: 'Where to buy',
    buyLead: 'LUSHAURA is sold on Amazon. Orders, delivery and returns are handled there.',
  },

  families: {
    'compact-mirrors': {
      name: 'Compact mirrors', short: 'Mirrors',
      title: 'Korean Mother-of-Pearl Compact Mirrors | LUSHAURA',
      description: 'Five najeon compact mirrors with plum, butterfly, garden and peony motifs. Two mirrors inside, about 2.4 in wide. See each on Amazon.',
      lead: 'A shell-topped lid outside, two mirrors inside. About 2.4 in wide, so it slips into a small bag.',
      facts: [
        ['Size', 'About 2.4 × 2.6 in (6 × 6.5 cm), including the hinge and clasp'],
        ['Material', 'Stainless steel, natural shell'],
        ['Inside', 'Two mirrors'],
      ],
      stories: [
        { image: 'scenes/plum', alt: 'Plum blossom and garden mirrors beside a white plum pen on a sunlit tabletop', title: 'Printed on real shell', body: 'Under each picture is a thin layer of natural shell. The artwork is printed on it, then sealed under a clear, rounded finish. The shell still shows through, so the colors move when you tilt the lid.' },
      ],
    },
    'ballpoint-pens': {
      name: 'Ballpoint pens', short: 'Pens',
      title: 'Mother-of-Pearl Ballpoint Pens in a Gift Case | LUSHAURA',
      description: 'Four black ballpoint pens with Korean mother-of-pearl: dragon, crane, white plum and red plum. Each comes in a black gift case.',
      lead: 'A glossy black barrel, a shell motif and gold-tone trim. Each pen comes in a black gift case.',
      facts: [
        ['Length', 'About 5.1 in (13 cm)'],
        ['Finish', 'Glossy black barrel with shell, gold-tone clip and rings'],
        ['Refill', 'Replaceable'],
        ['Comes with', 'Black gift case'],
      ],
      stories: [
        { image: 'scenes/gift', alt: 'A crane and flower pen in its black gift case beside a crane jewelry box', title: 'Ready to hand over', body: 'The pen arrives lying in a black case, so there is nothing to wrap. Pick the motif for the person: a dragon for someone moving up, plum blossoms for someone who kept going.' },
      ],
    },
    'jewelry-boxes': {
      name: 'Jewelry boxes', short: 'Jewelry boxes',
      title: 'Korean Mother-of-Pearl Jewelry Boxes | LUSHAURA',
      description: 'Four small black jewelry boxes with najeon shell work: butterfly, crane, crane and pine, and peony. Sizes in inches and centimeters.',
      lead: 'Four small boxes for rings and everyday pieces, from a 4-inch square box to a double box with four drawers.',
      facts: [
        ['Decoration', 'Mother-of-pearl'],
        ['Closure', 'Metal clasp'],
      ],
      stories: [
        { image: 'scenes/velvet', alt: 'The butterfly double box open, two drawers pulled out to show the red lining', title: 'Two halves, four drawers', body: 'The butterfly box opens from the center. Swing the halves apart and four small drawers face you, each lined in red.' },
      ],
    },
    'business-card-holders': {
      name: 'Business card holders', short: 'Card holders',
      title: 'Mother-of-Pearl Business Card Holders | LUSHAURA',
      description: 'Slim steel business card holders with a Korean mother-of-pearl front. Holds about 10 US or Japanese size cards. Comes in a black gift box.',
      lead: 'A slim steel case with a shell front. Holds about 10 cards, US or Japanese size.',
      facts: [
        ['Size', 'About 3.6 × 2.2 in (9.2 × 5.7 cm)'],
        ['Material', 'Stainless steel, natural shell'],
        ['Holds', 'About 10 business cards'],
        ['Fits', 'US cards (3.5 × 2 in) and Japanese cards (91 × 55 mm)'],
        ['Comes with', 'Black gift box'],
      ],
      stories: [
        { image: 'scenes/card-holder-open', alt: 'A steel business card holder standing open with blank cards inside', title: 'Shell outside, plain steel inside', body: 'The front is a thin layer of natural shell with the artwork printed on it, sealed under a clear finish. Lift the lid and the rest is steel, sized for US and Japanese cards.' },
      ],
    },
    'card-cases': {
      name: 'Card cases', short: 'Card cases',
      title: 'Mother-of-Pearl RFID-Blocking Card Cases | LUSHAURA',
      description: 'Slim aluminum card cases with Korean mother-of-pearl: dragon, crane and pine, scrolling vine. Press the lever and your cards fan out.',
      lead: 'Press the lever and your cards fan out in steps. The aluminum body blocks RFID scanning.',
      facts: [
        ['Size', 'About 3.7 × 2.4 in (9.5 × 6 cm)'],
        ['Material', 'Aluminum with mother-of-pearl decoration'],
        ['Holds', `Up to ${CARD_CASE_MAX} cards`],
        ['Protection', 'Blocks RFID scanning'],
      ],
      stories: [
        { image: 'scenes/dragon', alt: 'Dragon card case with cards fanned out of one side, beside a dragon pen', title: 'One press, every card', body: 'Press the lever and all your cards slide out together, stepped so you can see each edge and pull the one you want.' },
      ],
    },
  },

  family: {
    choose: 'Choose a motif',
    meaning: 'Meaning',
    size: 'Size',
    details: 'The details',
    features: 'Features',
    sizes: 'Four sizes',
    care: 'Care',
    careBody: 'Wipe it with a dry, soft cloth. Keep it out of direct sun, heat and moisture.',
    questions: 'Questions',
    allQuestions: 'All questions',
    sameMotif: 'The same motif on other pieces',
    openCaption: 'Shown open: White Butterfly',
    tapNote: 'Take your card out to tap and pay. The case blocks the signal.',
    video: 'See it in ten seconds',
    playVideo: 'Play video',
  },

  buy: {
    us: 'View on Amazon US',
    jpFromUs: 'Amazon Japan',
    jp: 'View on Amazon Japan',
    soon: 'Coming soon to Amazon US',
    shipNote: 'Amazon shows whether it ships to your address at checkout.',
    price: 'See current price on Amazon',
    statusUs: 'Amazon US',
    statusJp: 'Amazon Japan',
    usSoonBody: 'Coming soon to Amazon US.',
    usLiveBody: 'Pieces listed on Amazon US have their own button on the product page.',
    jpBody: 'All 19 pieces are listed. Amazon shows whether it ships to your address at checkout.',
    shop: 'Shop by type',
  },

  motifs: {
    title: 'Korean Motifs and Their Meanings | LUSHAURA',
    description: 'Crane, dragon, butterfly, plum blossom, peony and more. What each Korean mother-of-pearl motif wishes for, and the pieces that carry it.',
    h1: 'Choose by motif',
    lead: 'Each picture stands for a wish. Move across the shell and watch the light change.',
    leadTouch: 'Each picture stands for a wish. Scroll and watch the light cross the shell.',
    jump: 'Jump to a motif',
    pieces: 'On these pieces',
  },

  gifts: {
    title: 'Korean Mother-of-Pearl Gifts by Occasion | LUSHAURA',
    description: 'Gift ideas in Korean mother-of-pearl for a new job, graduation, Mother’s Day, birthdays and long-life milestones.',
    h1: 'A small gift with a meaning',
    lead: 'Start with the occasion. The motif says the rest.',
    boxTitle: 'What comes boxed',
    boxBody: 'Pens come in a black gift case, and business card holders in a black gift box.',
    boxAlt: 'Crane in Clouds card holder in its black gift box with gray satin',
    motifLink: 'Read what each motif means',
  },
  occasions: [
    { name: 'New job or promotion', why: 'A card holder for the first exchange, or a dragon for the climb.' },
    { name: 'Graduation', why: 'A pen to sign the next chapter. Four motifs to choose from.' },
    { name: 'Mother’s Day or a birthday', why: 'A mirror for the handbag, or peonies for the dresser.' },
    { name: 'A long-life milestone', why: 'Cranes, pines and turtles all wish for many more years.' },
  ],

  about: {
    title: 'What Is Najeon? Korean Mother-of-Pearl and Its Care | LUSHAURA',
    description: 'Najeon is the Korean craft of decorating with thin shell. How LUSHAURA pieces are finished, why the color shifts, and how to care for them.',
    h1: 'Real shell, no two alike',
    lead: 'Najeon is the Korean craft of decorating with thin pieces of shell. The color comes from the shell itself, so it shifts from pink to green to blue as the light moves.',
    heroAlt: 'Close view of a crane and pine jewelry box, shell pines shining pink and green',
    blocks: [
      { title: 'Why every piece is a little different', body: 'The motif is the same on every piece. The shell under it is not. Grain and color vary from one to the next, the way they do on any natural material.' },
      { title: 'How the artwork is made', body: 'On the compact mirrors and business card holders, the artwork is printed on a thin layer of natural shell and sealed under a clear finish. We say so because it matters: the shimmer is real shell, and the fine lines are print.' },
      { title: 'What LUSHAURA does', body: 'LUSHAURA selects small Korean mother-of-pearl pieces that are easy to use every day and easy to give, and introduces them to people in Japan and the United States.' },
    ],
    careTitle: 'Looking after it',
    care: ['Wipe with a dry, soft cloth.', 'Keep it out of direct sun.', 'Keep it away from heat and moisture.'],
    detailAlt: 'Peony jewelry box in sunlight, with light catching a shell butterfly on the lid',
  },

  faq: {
    title: 'Questions About Our Mother-of-Pearl Pieces | LUSHAURA',
    description: 'Is it real shell? Will it match the photo? Care, card cases, pen refills and where LUSHAURA is sold.',
    h1: 'Questions',
    items: {
      real: { q: 'Is it real mother-of-pearl?', a: 'Yes, thin natural shell. On the compact mirrors and business card holders, the artwork is printed on the shell and sealed under a clear finish.' },
      photo: { q: 'Will mine look exactly like the photo?', a: 'The motif will. The shell grain and color vary a little on every piece.' },
      care: { q: 'How do I take care of it?', a: 'Wipe it with a dry, soft cloth. Keep it out of direct sun, heat and moisture.' },
      tap: { q: 'Can I tap to pay with a card inside the case?', a: 'No. The case blocks the signal, so take the card out first.' },
      refill: { q: 'Can I replace the pen refill?', a: 'Yes, the refill can be replaced.' },
      usSoon: { q: 'Is LUSHAURA sold in the US?', a: 'Not on Amazon US yet. You can see every piece on Amazon Japan now.' },
      usLive: { q: 'Is LUSHAURA sold in the US?', a: 'Yes, on Amazon US. Pieces that are not listed there yet can be seen on Amazon Japan.' },
    },
  },

  privacy: {
    title: 'Privacy | LUSHAURA',
    description: 'This site uses no cookies, analytics or contact forms. What our host and Amazon may process.',
    h1: 'Privacy',
    body: [
      'This site does not use cookies, analytics tools or contact forms, and it does not ask for your name, address or payment details.',
      'If you close the Japanese-language notice at the top of a page, your browser remembers that until you close the tab. It is not sent to us.',
      'The site is hosted by Cloudflare, which may process access logs, such as IP addresses, for security and operation.',
      'When you follow a link to Amazon, Amazon’s own privacy policy applies.',
    ],
  },

  footer: { shop: 'Shop', learn: 'Learn', line: 'Korean mother-of-pearl for everyday use', sold: 'Sold on Amazon. Prices, delivery and returns are handled there.', contact: 'Contact' },
};
