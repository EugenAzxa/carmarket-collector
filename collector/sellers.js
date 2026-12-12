// Sellers (media resellers). Each one brings their own brand: colors, logo, plate frame.
window.SELLERS = {
  'lex-auto': {
    id: 'lex-auto',
    name: 'Lex Auto',
    plate: 'ЛЕКСАВТО',
    person: 'Лёха Лекс Авто',
    title: 'Тачки от Лекс Авто',
    tagline: 'Наши цены реальны. Здесь продаются авто, на которых ты точно заработаешь.',
    city: 'Санкт-Петербург',
    subscribers: 229000,
    media: { photos: '64.7K', videos: '5.47K' },
    avatar: 'assets/img/sellers/lex-auto/avatar.jpg',
    cutout: 'assets/img/sellers/lex-auto/lexa-cutout.png',
    cover: 'assets/img/sellers/lex-auto/lexa-rr2.jpg',
    theme: 'neon',
    colors: { a: '#ff2bd6', b: '#7a2cff', gold: '#f2b84b' },
    verified: true,
    rkn: 'https://clck.ru/3Qu5pP',
    links: {
      channel: 'https://t.me/lexautospb13',
      contact: 'https://t.me/lexautospb',
      instagram: 'https://www.instagram.com/lex_auto_spb/',
      max: 'https://max.ru/lex_auto_ru'
    },
    phone: '+79991679220',
    phoneLabel: '+7 999 167-92-20',
    contactHandle: 'lexautospb',
    // posted in the channel but not on sale yet
    upcoming: [
      {
        title: 'Volkswagen Polo рестайлинг 2020',
        img: 'assets/img/cars/anons-vw-polo-2020.jpg',
        price: 950000,
        avito: 1200000,
        specs: ['1.6 бензин, автомат', '96 000 км по базе', '3 владельца'],
        note: 'Не такси, не каршеринг. Почти вся в родной краске, буквально 2 окраса.',
        source: 'https://t.me/lexautospb13/163130'
      }
    ]
  }
};

// Board channel: strangers' cars, contacts stay in the post, so no phone here
window.SELLERS['nizherinka'] = {
  id: 'nizherinka',
  name: 'Ниже рынка СПБ',
  plate: 'НИЖЕ РЫНКА',
  person: 'Доска объявлений',
  title: 'Ниже рынка СПБ',
  tagline: 'Канал-доска: частники и перекупы выставляют машины по первым ценам Питера. Контакт продавца - в посте.',
  city: 'Санкт-Петербург',
  subscribers: 132000,
  avatar: 'assets/img/sellers/nizherinka/avatar.jpg',
  logo: 'assets/img/sellers/nizherinka/avatar.jpg',
  cutout: null,
  theme: 'neon',
  colors: { a: '#2bb8ff', b: '#2c4dff', gold: '#f2b84b' },
  verified: false,
  links: { channel: 'https://t.me/nizherinkaspb1', contact: 'https://t.me/lexautospb' },
  contactHandle: 'lexautospb',
  upcoming: []
};

// Reseller channels read by collector/boards.py since 13.11.2026. A card opens its post in the channel,
// contacts stay there, so no phones here.
const board = (id, o) => ({
  id, cutout: null, theme: 'neon', verified: false, upcoming: [],
  avatar: `assets/img/sellers/${id}/avatar.jpg`, logo: `assets/img/sellers/${id}/avatar.jpg`,
  colors: { a: o.a, b: o.b, gold: '#f2b84b' },
  links: { channel: `https://t.me/${o.channel}`, contact: `https://t.me/${o.channel}` }, contactHandle: o.channel,
  ...o
});
window.SELLERS['amstepdam'] = board('amstepdam', {
  name: 'AMSTEPDAM', plate: 'AMSTEPDAM', person: 'Перекуп из Челябинска', title: 'AMSTEPDAM',
  tagline: 'Недорогие машины с запасом до рынка: цена, рынок и состояние в каждом посте.',
  city: 'Челябинск', subscribers: 55800, channel: 'AMSTEPDAM174', a: '#e8e8e8', b: '#3a3a3a'
});
window.SELLERS['avtobutik74'] = board('avtobutik74', {
  name: 'АвтоБутик74', plate: 'АВТОБУТИК74', person: 'Выкуп и продажа авто', title: 'АвтоБутик74',
  tagline: 'Выкуп авто в Челябинской области и по России, продажа ниже рынка, импорт из Китая.',
  city: 'Челябинск', subscribers: 4600, channel: 'avtodarom74', a: '#c8963e', b: '#3b2a12'
});
window.SELLERS['deshman-auto'] = board('deshman-auto', {
  name: 'DESHMAN_AUTO', plate: 'DESHMAN', person: 'Перекупы Казани', title: 'DESHMAN_AUTO',
  tagline: 'Авто по первым ценам РФ: рыночная стоимость и цена в каждом посте.',
  city: 'Казань', subscribers: 48300, channel: 'deshman_autokzn', a: '#8fb4ff', b: '#16213d'
});
window.SELLERS['evgen-avto'] = board('evgen-avto', {
  name: 'EVGEN AVTO', plate: 'EVGEN AVTO', person: 'Строго ниже рынка', title: 'EVGEN AVTO',
  tagline: 'Видеообзоры машин строго ниже рынка, цена и время продажи в посте.',
  city: 'Москва', subscribers: 272000, channel: 'evgenavtooo', a: '#ffffff', b: '#1c1c1c'
});
// Added 13.11.2026 (second batch). City only where the channel says it, otherwise empty.
window.SELLERS['livo-cars'] = board('livo-cars', {
  name: 'LIVO CARS', plate: 'LIVO CARS', person: 'Выкуп и продажа авто', title: 'LIVO CARS',
  tagline: 'Выкуп, продажа и комиссия авто.',
  city: 'Москва', subscribers: 162, channel: 'livocars', a: '#d61a1a', b: '#350606'
});
window.SELLERS['oleg-auto'] = board('oleg-auto', {
  name: 'Oleg авто', plate: 'OLEG АВТО', person: 'Импорт авто', title: 'Oleg авто',
  tagline: 'Привоз авто из Китая, ОАЭ, Грузии и Кореи.',
  city: 'Казань', subscribers: 606, channel: 'oleg_auto_import', a: '#c98a3e', b: '#28190a'
});
window.SELLERS['kupil-prodal'] = board('kupil-prodal', {
  name: 'Kupil_prodal495', plate: 'KUPIL PRODAL', person: 'Покупка и продажа авто', title: 'Kupil_prodal495',
  tagline: 'Покупка и продажа авто по лучшим ценам.',
  city: 'Москва', subscribers: 7790, channel: 'kupil_prodal495', a: '#ee2525', b: '#3b0909'
});
window.SELLERS['perekup-bez-cenzury'] = board('perekup-bez-cenzury', {
  name: 'Перекуп Без Цензуры', plate: 'БЕЗ ЦЕНЗУРЫ', person: 'Перекуп из Екатеринбурга', title: 'Перекуп Без Цензуры',
  tagline: 'Канал перекупа: цена и рынок в каждом посте.',
  city: 'Екатеринбург', subscribers: 17700, channel: 'Cenzura_Auto', a: '#e0201f', b: '#2a0404'
});
window.SELLERS['tfk-avto'] = board('tfk-avto', {
  name: 'ТФК Авто', plate: 'ТФК АВТО', person: 'Авто по низу рынка', title: 'ТФК Авто',
  tagline: 'Авто по низу рынка и выкуп.',
  city: 'Казань', subscribers: 15600, channel: 'TFKavto', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['kss-auto'] = board('kss-auto', {
  name: 'KSS Auto', plate: 'KSS AUTO', person: 'Авто из-за рубежа и в наличии', title: 'KSS Auto',
  tagline: 'Авто из Кореи, ОАЭ, Германии, Китая и в наличии в РФ.',
  city: '', subscribers: 3040, channel: 'KSSAuto', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['nazauto'] = board('nazauto', {
  name: 'nazauto', plate: 'NAZAUTO', person: 'Выкуп, продажа, обмен', title: 'nazauto',
  tagline: 'Выкуп, продажа, обмен и комиссия.',
  city: '', subscribers: 298, channel: 'prodajaobmmeen', a: '#d0353b', b: '#340d0e'
});
window.SELLERS['dab-auto'] = board('dab-auto', {
  name: 'DAB AUTO', plate: 'DAB AUTO', person: 'Авто ниже рынка', title: 'DAB AUTO',
  tagline: 'Авто ниже рынка: продавай и покупай быстро.',
  city: '', subscribers: 90500, channel: 'dab_auto', a: '#1d8ff0', b: '#021d32'
});
window.SELLERS['qavarsky'] = board('qavarsky', {
  name: 'Qavarsky Auto', plate: 'QAVARSKY', person: 'Выкуп и продажа', title: 'Qavarsky Auto',
  tagline: 'Авто ниже рынка, выкуп и продажа в любом состоянии.',
  city: '', subscribers: 5300, channel: 'qavarsky', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['avtotekar'] = board('avtotekar', {
  name: 'Автотекарь', plate: 'АВТОТЕКАРЬ', person: 'Авто ниже рынка в Казани', title: 'Автотекарь',
  tagline: 'Выкуп, продажа и комиссия, авто ниже рынка.',
  city: 'Казань', subscribers: 19800, channel: 'na_perekidauto', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['petrovv-avto'] = board('petrovv-avto', {
  name: 'PETROVV AVTO', plate: 'PETROVV', person: 'Авто ниже рынка', title: 'PETROVV AVTO',
  tagline: 'Продажа авто ниже рынка с зазором до первых цен.',
  city: 'Ивантеевка', subscribers: 8530, channel: 'petrovvavto', a: '#d0604f', b: '#2e1410'
});
window.SELLERS['kostya-v-dele'] = board('kostya-v-dele', {
  name: 'Костя в деле', plate: 'КОСТЯ В ДЕЛЕ', person: 'Авто ниже рынка', title: 'Костя в деле',
  tagline: 'Покупка и продажа авто ниже рынка, живые тачки с запасом.',
  city: 'Москва', subscribers: 13600, channel: 'perecupskostey', a: '#c98a3e', b: '#26180c'
});
window.SELLERS['2d-auto'] = board('2d-auto', {
  name: '2D AUTO', plate: '2D AUTO', person: 'Выкуп и продажа', title: '2D AUTO',
  tagline: 'Выкуп и продажа самых выгодных вариантов.',
  city: '', subscribers: 6710, channel: 'Auto2D181', a: '#d93a38', b: '#270909'
});
window.SELLERS['evan-perekup'] = board('evan-perekup', {
  name: 'Эван Перекуп', plate: 'ЭВАН ПЕРЕКУП', person: 'Продажа, выкуп, подбор', title: 'Эван Перекуп',
  tagline: 'Продажа, выкуп и подбор авто, доставка автовозом по России.',
  city: 'Санкт-Петербург', subscribers: 782, channel: 'evanperekup', a: '#d03030', b: '#280707'
});

// third batch, 12.12.2026 (collector/boards.py SOURCES); city only where the channel says it
window.SELLERS['ben-auto'] = board('ben-auto', {
  name: 'BEN-AUTO', plate: 'BEN-AUTO', person: 'Авто по низу рынка', title: 'BEN-AUTO',
  tagline: '10 лет в автопродажах: самые жирные варианты по низу рынка с хорошим зазором.',
  city: '', subscribers: 63200, channel: 'benauto777', a: '#e83032', b: '#340909'
});
window.SELLERS['chester'] = board('chester', {
  name: 'Тачки от Честера', plate: 'ЧЕСТЕР', person: 'Перекуп Илья Честер', title: 'Тачки от Честера',
  tagline: 'Машины, на которых зарабатывают: рынок, оценка Авито и цена в каждом посте.',
  city: '', subscribers: 25700, channel: 'chester_perekup76', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['ponizu61'] = board('ponizu61', {
  name: 'PONIZU61', plate: 'PONIZU61', person: 'Перекуп Дмитрий из Ростова', title: 'PONIZU61',
  tagline: 'Личные авто ниже первых цен, на которых можно заработать.',
  city: 'Ростов-на-Дону', subscribers: 39000, channel: 'PONIZU61', a: '#ddcc3b', b: '#342f09'
});
window.SELLERS['pontorezka'] = board('pontorezka', {
  name: 'Понторезка продажи', plate: 'ПОНТОРЕЗКА', person: 'Автомобили ниже рынка', title: 'Понторезка продажи',
  tagline: 'Автомобили ниже рынка, можно предложить своё авто.',
  city: '', subscribers: 19400, channel: 'PontorezkaSALE7777', a: '#ade830', b: '#263409'
});
window.SELLERS['revup-cars'] = board('revup-cars', {
  name: 'RevUpCars', plate: 'REVUP CARS', person: 'Купить и продать авто', title: 'RevUpCars',
  tagline: 'Покупка, продажа и комиссия автомобилей.',
  city: '', subscribers: 38700, channel: 'RevUpCars999', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['tur-avto'] = board('tur-avto', {
  name: 'TUR_AVTO', plate: 'TUR AVTO', person: 'Ниже рынка', title: 'TUR_AVTO',
  tagline: 'Обзоры и продажа авто ниже рынка: цена в посте до старта продаж.',
  city: '', subscribers: 93100, channel: 'TurAvto71', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['perekupskij-dvizh'] = board('perekupskij-dvizh', {
  name: 'Перекупский Движ', plate: 'ДВИЖ', person: 'Выкуп и продажа 24/7', title: 'Перекупский Движ',
  tagline: 'Выкуп и продажа авто в любом состоянии, недорогие машины на ходу.',
  city: '', subscribers: 16300, channel: 'perekypskydvij', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['dimon-d'] = board('dimon-d', {
  name: 'Димон Д', plate: 'ДИМОН Д', person: 'Лично проверенные авто', title: 'Димон Д',
  tagline: 'Юмор, спорт и продажа лично проверенных авто.',
  city: '', subscribers: 51300, channel: 'mydmitriyacc', a: '#5ccd6a', b: '#0e2e12'
});
window.SELLERS['pervaya-cena'] = board('pervaya-cena', {
  name: 'Первая цена', plate: 'ПЕРВАЯ ЦЕНА', person: 'Срочный выкуп', title: 'Первая цена',
  tagline: 'Срочный выкуп и продажа авто по первой цене.',
  city: '', subscribers: 62200, channel: 'pervaya_cena001', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['avtotochka'] = board('avtotochka', {
  name: 'АвтоТочка', plate: 'АВТОТОЧКА', person: 'Строго по низу рынка', title: 'АвтоТочка',
  tagline: 'Продажа и выкуп автомобилей строго по низу рынка.',
  city: '', subscribers: 1860, channel: 'avtotohka', a: '#a67372', b: '#251717'
});
window.SELLERS['borovoi-auto'] = board('borovoi-auto', {
  name: 'Borovoi Auto', plate: 'BOROVOI', person: 'Выкуп и продажа', title: 'Borovoi Auto',
  tagline: 'Машины с реальными ценами, авто из Японии и Кореи, помощь с доставкой в другие города.',
  city: '', subscribers: 1710, channel: 'borovoi_auto27', a: '#cb744c', b: '#2f180d'
});
window.SELLERS['lpa'] = board('lpa', {
  name: 'LOW PRICE AUTO', plate: 'LPA', person: 'Выкуп и продажа', title: 'LOW PRICE AUTO',
  tagline: 'Выкуп и продажа автомобилей по низу рынка, работают 24/7.',
  city: 'Воронеж', subscribers: 3290, channel: 'lowpriceauto36', a: '#727ca6', b: '#171a25'
});
window.SELLERS['ars-auto'] = board('ars-auto', {
  name: 'ARS-AUTO', plate: 'ARS-AUTO', person: 'Выкуп и продажа', title: 'ARS-AUTO',
  tagline: 'Выкуп и продажа авто ниже рынка по всей России.',
  city: 'Чебоксары', subscribers: 3660, channel: 'Ars_avto_cheb21', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['kuzbass-auto'] = board('kuzbass-auto', {
  name: 'КузбассАвтоМаркет', plate: 'КУЗБАСС', person: 'Выгодные авто', title: 'КузбассАвтоМаркет',
  tagline: 'Надёжный путь к выгодному авто.',
  city: '', subscribers: 3640, channel: 'KuzbassAutoMarket', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['perekupil'] = board('perekupil', {
  name: 'PEREKUPIL АВТО', plate: 'PEREKUPIL', person: 'Выкуп в любом состоянии', title: 'PEREKUPIL АВТО',
  tagline: 'Выкуп авто в любом состоянии и японские машины.',
  city: '', subscribers: 11100, channel: 'perekupilfatei', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['friends-auto'] = board('friends-auto', {
  name: 'FRIENDS AUTO', plate: 'FRIENDS AUTO', person: 'Лучшие цены', title: 'FRIENDS AUTO',
  tagline: 'Лучшие цены на автомобили и комиссионная продажа.',
  city: '', subscribers: 1420, channel: 'friendsauto72', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['rich-auto'] = board('rich-auto', {
  name: 'Rich Auto', plate: 'RICH AUTO', person: 'Продажа и подбор', title: 'Rich Auto',
  tagline: 'Продажа, выкуп и подбор автомобилей, trade-in.',
  city: 'Ростов-на-Дону', subscribers: 50, channel: 'rich_auto_rnd', a: '#e8e8e8', b: '#2a2a2a'
});
window.SELLERS['andryuha-na-hajpe'] = board('andryuha-na-hajpe', {
  name: 'Андрюха На Хайпе', plate: 'НА ХАЙПЕ', person: 'Машины и выкуп', title: 'Андрюха На Хайпе',
  tagline: 'Перекуп: машины в продаже и выкуп авто.',
  city: '', subscribers: 5240, channel: 'babincov1', a: '#e8e8e8', b: '#2a2a2a'
});

// Not connected yet: public channel facts only, no cars and no phones until the seller agrees
window.SELLERS['mr-perekup'] = {
  id: 'mr-perekup',
  name: 'MR.PEREKUP',
  plate: 'MR.PEREKUP',
  person: 'Продажа и выкуп авто',
  title: 'MR.PEREKUP',
  tagline: 'Продажа авто ниже рынка, с зазором от первых цен в РФ.',
  city: 'Москва',
  subscribers: 29300,
  avatar: 'assets/img/sellers/mr-perekup/avatar.jpg',
  logo: 'assets/img/sellers/mr-perekup/avatar.jpg',
  cutout: null,
  theme: 'neon',
  colors: { a: '#d3121f', b: '#5a0a12', gold: '#f2b84b' },
  verified: false,
  links: { channel: 'https://t.me/misterperekup', contact: 'https://t.me/misterperekup', max: 'https://max.ru/misterperekup' },
  contactHandle: 'misterperekup',
  upcoming: []
};

window.SELLERS['perekupy-rf'] = {
  id: 'perekupy-rf',
  name: 'Перекупы РФ',
  plate: 'ПЕРЕКУПЫ РФ',
  person: 'Канал по всей России',
  title: 'Перекупы РФ',
  tagline: 'Самые дешёвые автомобили по РФ.',
  city: 'Вся Россия',
  subscribers: 52100,
  avatar: 'assets/img/sellers/perekupy-rf/avatar.jpg',
  logo: 'assets/img/sellers/perekupy-rf/avatar.jpg',
  cutout: null,
  theme: 'neon',
  colors: { a: '#e0a100', b: '#3a2a05', gold: '#f2b84b' },
  verified: false,
  links: { channel: 'https://t.me/perecup_rf', contact: 'https://t.me/perecup_rfs' },
  contactHandle: 'perecup_rfs',
  upcoming: []
};

window.SELLERS['vlad-perekup'] = {
  id: 'vlad-perekup',
  name: 'Влад Перекуп из Питера',
  plate: 'ВЛАД ПЕРЕКУП',
  person: 'Влад',
  title: 'Влад Перекуп из Питера',
  tagline: 'Тут тачки, на которых ты точно заработаешь.',
  city: 'Санкт-Петербург',
  subscribers: 12600,
  avatar: 'assets/img/sellers/vlad-perekup/avatar.jpg',
  logo: 'assets/img/sellers/vlad-perekup/avatar.jpg',
  cutout: null,
  theme: 'neon',
  colors: { a: '#2f8cff', b: '#0f3f8c', gold: '#f2b84b' },
  verified: false,
  links: { channel: 'https://t.me/vlad_perekup', contact: 'https://t.me/vito112', instagram: 'https://www.instagram.com/max.vladislav/' },
  contactHandle: 'vito112',
  upcoming: []
};
