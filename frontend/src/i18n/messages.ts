import type { PreferredLanguage } from '@/types/models';

export interface TranslationDictionary {
  tabs: {
    today: string;
    pastor: string;
    journal: string;
    game: string;
  };
  common: {
    close: string;
    loading: string;
    save: string;
    signOut: string;
    offlineReading: string;
    offlinePastorNotice: string;
    offlineFinishNotice: string;
    syncingPending: string;
    you: string;
    pastor: string;
    daysSingular: string;
    daysPlural: string;
    graceAvailable: string;
    pts: string;
  };
  personas: {
    BRO: { title: string; short: string; desc: string };
    SHEPHERD: { title: string; short: string; desc: string };
    COACH: { title: string; short: string; desc: string };
  };
  reminders: {
    level1Title: string;
    level1Desc: string;
    level2Title: string;
    level2Desc: string;
    level3Title: string;
    level3Desc: string;
  };
  ageTiers: {
    label: string;
    KID: string;
    TEEN: string;
    ADULT: string;
  };
  focusLock: {
    heading: string;
    copy: string;
    stepReading: string;
    stepReflection: string;
  };
  onboarding: {
    subtitle: string;
    beginJournal: string;
    signIn: string;
    username: string;
    firstName: string;
    optional: string;
    password: string;
    passwordRegisterLabel: string;
    passwordPlaceholder: string;
    birthDateLabel: string;
    personaQuickLabel: string;
    customStyleLabel: string;
    customStylePlaceholder: string;
    languageLabel: string;
    reminderTimeLabel: string;
    reminderLevelLabel: string;
    openingJournal: string;
    signInCta: string;
    preparingJournal: string;
    openTodaysMana: string;
    signInError: string;
    registerError: string;
  };
  today: {
    openConversation: string;
    preparingMana: string;
    noManaYet: string;
    checkAgain: string;
    switchToCandlelight: string;
    switchToParchment: string;
    preferencesTitle: string;
    personaBaseLabel: string;
    customStyleFreeLabel: string;
    customStylePlaceholder: string;
    preferredLanguageLabel: string;
    savePreferences: string;
    preferencesSaved: string;
    preferencesError: string;
    testFocusLock: string;
    adaptedForKid: string;
    adaptedForTeen: string;
    viewOriginalMana: string;
    viewAdaptedMana: string;
  };
  pastor: {
    dialogueHeading: string;
    finishAndSave: string;
    saving: string;
    queuedOffline: string;
    openingConversation: string;
    composerPlaceholder: string;
    sendAriaLabel: string;
    starterChip1: string;
    starterChip2: string;
  };
  journal: {
    eyebrow: string;
    title: string;
    subtitle: string;
    emptyHeading: string;
    emptyCopyBefore: string;
    emptyCopyHighlight: string;
    emptyCopyAfter: string;
    coreTakeaway: string;
    todaysStep: string;
    tapToReadArchive: string;
  };
  game: {
    eyebrow: string;
    title: string;
    level1: string;
    level2: string;
    level3: string;
    levelPrefix: string;
    emptyDeck: string;
    tapWordsOrder: string;
    reset: string;
    checkVerse: string;
    recallHint: string;
    blankLabel: string;
    wordPlaceholder: string;
    verifyRecall: string;
    nextVerse: string;
    wellRemembered: string;
    wrongChoice: string;
    wrongTiles: string;
    wrongRecall: string;
  };
}

export const MESSAGES: Record<PreferredLanguage, TranslationDictionary> = {
  mg: {
    tabs: {
      today: 'Anio',
      pastor: 'Mpitandrina',
      journal: 'Boky',
      game: 'Lalao',
    },
    common: {
      close: 'Hidio',
      loading: 'Eo am-panomanana…',
      save: 'Tehirizo',
      signOut: 'Hivoaka',
      offlineReading: 'Mamaky ivelan’ny tambajotra avy amin’ny tahirinao eto an-toerana.',
      offlinePastorNotice:
        'Tsy misy tambajotra — Hamaly sy hitahiry ny karatrao ny Mpitandrina raha vao miverina ny fifandraisana.',
      offlineFinishNotice:
        'Tsy misy tambajotra — Ho voaforona sy voatahiry ny Karatra Famintinana raha vao miverina ny tambajotra.',
      syncingPending: 'Mampifanaraka ny fisaintsainana miandry ({count})…',
      you: 'Ianao',
      pastor: 'Mpitandrina',
      daysSingular: 'Andro',
      daysPlural: 'Andro',
      graceAvailable: '{count} Andro Fahasoavana azo ampiasaina',
      pts: 'isa',
    },
    personas: {
      BRO: {
        title: 'Zoky / Namana',
        short: 'Zoky',
        desc: 'Mahitsy, akaiky ary mampahery toy ny zoky sy namana mahatoky.',
      },
      SHEPHERD: {
        title: 'Mpiandry Tsara Fanahy',
        short: 'Mpiandry',
        desc: 'Malemy fanahy, maharitra, mampionona ary mamelombelona.',
      },
      COACH: {
        title: 'Mpampianatra Mahitsy',
        short: 'Mpampianatra',
        desc: 'Mazava, azo ampiharina ary manampy amin’ny fankatoavana isan’andro.',
      },
    },
    reminders: {
      level1Title: 'Fampahatsiahivana Malefaka',
      level1Desc: 'Fampandrenesana tsotra amin’ny ora nofidinao isan’andro.',
      level2Title: 'Fanairana Maharitra',
      level2Desc: 'Mijanona hita mandra-panokafanao ny Mana anio.',
      level3Title: 'Fifantohana Fotoana Mangina',
      level3Desc: 'Mifantoka amin’ny famakiana anio sy valinteny 1 alohan’ny hanokafana ny fizarana hafa.',
    },
    ageTiers: {
      label: 'Fampifanarahana araka ny taona:',
      KID: 'Ankizy (<13) — teny tsotra, mafana ary feno fifaliana',
      TEEN: 'Tanora (13–17) — marina, akaiky ny fiainana andavanandro',
      ADULT: 'Olon-dehibe (18+) — lalina, hendry ary mifandray amin’ny andraikitra',
    },
    focusLock: {
      heading: 'Fotoana Mangina',
      copy: 'Fotoana Mangina — Vitao ny famakiana anio sy fifanakalozana 1 mba hanokafana ny fizarana rehetra.',
      stepReading: 'Famakiana Anio',
      stepReflection: 'Fisaintsainana 1 miaraka amin’ny Mpitandrina',
    },
    onboarding: {
      subtitle:
        'Latabatra mangina isan’andro hamakiana ny Soratra Masina, hisaintsainana ary hitadidiana ny Tenin’Andriamanitra.',
      beginJournal: 'Hanomboka Boky',
      signIn: 'Hiditra',
      username: 'Anarana fidirana',
      firstName: 'Fanampin’anarana',
      optional: 'Tsy voatery',
      password: 'Teny miafina',
      passwordRegisterLabel: 'Teny miafina (farafahakeliny litera 12)',
      passwordPlaceholder: 'Ampiasao fehezanteny mora tadidy misy litera 12 farafahakeliny',
      birthDateLabel: 'Daty nahaterahana (mampifanaraka ny fomba firesaky ny Mpitandrina)',
      personaQuickLabel: 'Fomba firesaky ny Mpitandrina (Safidy fanombohana)',
      customStyleLabel: 'Na soraty malalaka izay fomba tianao hiresahany aminao',
      customStylePlaceholder:
        'Ohatra: Miresaha toy ny raiamandreny mampiasa ohabolana malagasy, ataovy fohy ny maraina, na ampio aho hivavaka ho an’ny fianarako…',
      languageLabel: 'Fiteny',
      reminderTimeLabel: 'Ora fampahatsiahivana isan’andro',
      reminderLevelLabel: 'Ambaratongan’ny Fampahatsiahivana',
      openingJournal: 'Eo am-panokafana ny bokinao…',
      signInCta: 'Hiditra ao amin’ny Mofon’Aina',
      preparingJournal: 'Eo am-panomanana ny bokinao…',
      openTodaysMana: 'Hanokatra ny Mana Anio',
      signInError: 'Tsy afaka niditra. Hamarino ny anarana sy teny miafina.',
      registerError: 'Tsy afaka namorona kaonty.',
    },
    today: {
      openConversation: 'Hanomboka resaka amin’ny Mpitandrina',
      preparingMana: 'Eo am-panomanana ny Mana anio…',
      noManaYet: 'Tsy mbola tonga ny Mana Isan’andro anio.',
      checkAgain: 'Hamarino indray',
      switchToCandlelight: 'Hifindra amin’ny maody hariva',
      switchToParchment: 'Hifindra amin’ny maody antoandro',
      preferencesTitle: 'Fandrindrana ny Boky',
      personaBaseLabel: 'Fomba firesaka fototra',
      customStyleFreeLabel: 'Fomba manokana tianao (Soratra malalaka)',
      customStylePlaceholder:
        'Soraty izay tianao — ohatra: ohabolana malagasy, fohy sy mazava ny maraina, na mifantoka amin’ny fiadanana…',
      preferredLanguageLabel: 'Fiteny safidy',
      savePreferences: 'Tehirizo ny fandrindrana',
      preferencesSaved: 'Voatahiry ny fandrindrana.',
      preferencesError: 'Tsy afaka nitahiry ny fandrindrana.',
      testFocusLock: 'Andramo ny Fotoana Mangina',
      adaptedForKid: 'Nohamoraina ho an’ny Ankizy (<13)',
      adaptedForTeen: 'Namboarina ho an’ny Tanora (13–17)',
      viewOriginalMana: 'Jereo ny lahatsoratra fototra',
      viewAdaptedMana: 'Hiverina amin’ny nohamoraina',
    },
    pastor: {
      dialogueHeading: 'Fifanakalozana ara-panahy',
      finishAndSave: 'Hamita & Hitahiry Karatra',
      saving: 'Mitahiry…',
      queuedOffline: 'Miandry tambajotra',
      openingConversation: 'Eo am-panokafana ny resaka mangina…',
      composerPlaceholder: 'Soraty eto ny fisaintsainanao…',
      sendAriaLabel: 'Handefa fisaintsainana',
      starterChip1: 'Mikasika zavatra mavesatra ao am-poko ity teny ity anio.',
      starterChip2: 'Ampio aho hahita dingana tsotra azo ampiharina anio.',
    },
    journal: {
      eyebrow: 'Bokim-panahy',
      title: 'Karatra Famintinana',
      subtitle:
        'Ny lesona, dingana hotanterahina ary vavaka voatahirinao. Kitiho ny karatra iray hamerenana ny resaka tamin’izany andro izany.',
      emptyHeading: 'Vonona ny pejin’ny bokinao.',
      emptyCopyBefore: 'Vitao ny resaka miaraka amin’ny Mpitandrina ary tsindrio ny ',
      emptyCopyHighlight: 'Hamita & Hitahiry Karatra',
      emptyCopyAfter: ' mba hitahirizana ny lesona voalohany.',
      coreTakeaway: 'Lesona Fototra',
      todaysStep: 'Dingana Anio',
      tapToReadArchive: 'Kitiho hamakiana ny resaka voatahiry',
    },
    game: {
      eyebrow: 'Fitadidiana Soratra Masina',
      title: 'Lalao Andininy',
      level1: 'Ambaratonga 1: Safidy',
      level2: 'Ambaratonga 2: Teny',
      level3: 'Ambaratonga 3: Tadidy',
      levelPrefix: 'Ambaratonga',
      emptyDeck: 'Vakio aloha ny Mana anio mba hanokafana andininy holalaovina.',
      tapWordsOrder: 'Tsindrio araka ny filaharany ny teny hamenoana ny banga',
      reset: 'Avereno',
      checkVerse: 'Hamarino ny Andininy',
      recallHint: 'Soraty ny teny banga (tsy maninona ny tsindrim-peo sy litera lehibe)',
      blankLabel: 'Banga',
      wordPlaceholder: 'Teny',
      verifyRecall: 'Hamarino ny Valiny',
      nextVerse: 'Andininy Manaraka',
      wellRemembered: 'Tena mahafinaritra! +{score} isa.',
      wrongChoice: 'Tsy izay ilay teny — vakio tsara ny manodidina ary andramo indray.',
      wrongTiles: 'Misy teny tsy amin’ny toerany. Kitiho ny banga feno hanovana azy.',
      wrongRecall: 'Kely sisa! Hamarino tsara ny teny mbola misy tsipika.',
    },
  },

  fr: {
    tabs: {
      today: "Aujourd'hui",
      pastor: 'Pasteur',
      journal: 'Journal',
      game: 'Jeu',
    },
    common: {
      close: 'Fermer',
      loading: 'Chargement…',
      save: 'Enregistrer',
      signOut: 'Se déconnecter',
      offlineReading: 'Lecture hors ligne depuis votre archive locale.',
      offlinePastorNotice:
        'Hors ligne — Votre Pasteur répondra et synchronisera votre carte dès le retour de la connexion.',
      offlineFinishNotice:
        'Hors ligne — Votre Carte Résumé sera générée et enregistrée dès la reconnexion.',
      syncingPending: 'Synchronisation de {count} réflexion(s) en attente…',
      you: 'Vous',
      pastor: 'Pasteur',
      daysSingular: 'Jour',
      daysPlural: 'Jours',
      graceAvailable: '{count} Jour(s) de Grâce disponible(s)',
      pts: 'pts',
    },
    personas: {
      BRO: {
        title: 'Grand Frère / Ami',
        short: 'Grand Frère',
        desc: 'Direct, authentique et encourageant comme un grand frère proche.',
      },
      SHEPHERD: {
        title: 'Berger Bienveillant',
        short: 'Berger',
        desc: 'Doux, patient, réconfortant et apaisant.',
      },
      COACH: {
        title: "Coach d'Étude Direct",
        short: 'Coach',
        desc: 'Clair, concret et orienté vers l’obéissance quotidienne.',
      },
    },
    reminders: {
      level1Title: 'Notification Douce',
      level1Desc: 'Un rappel discret chaque jour à l’heure choisie.',
      level2Title: 'Alarme Persistante',
      level2Desc: 'Reste visible jusqu’à ce que vous ouvriez la méditation du jour.',
      level3Title: 'Mode Recueillement (Focus Lock)',
      level3Desc: 'Reste centré sur la lecture et 1 échange avant de débloquer les autres onglets.',
    },
    ageTiers: {
      label: 'Adaptation générationnelle :',
      KID: 'Enfants (<13) — langage simple, chaleureux et joyeux',
      TEEN: 'Ados (13–17) — authentique, concret et proche du quotidien',
      ADULT: 'Adultes (18+) — profondeur, sagesse et persévérance quotidienne',
    },
    focusLock: {
      heading: 'Temps de Recueillement',
      copy: "Temps de Recueillement — Terminez la lecture du jour et 1 échange de réflexion pour débloquer le reste de l'application.",
      stepReading: 'Lecture du jour',
      stepReflection: '1 réflexion avec le Pasteur',
    },
    onboarding: {
      subtitle:
        'Un espace calme chaque matin pour lire les Écritures, méditer avec un accompagnement pastoral et mémoriser la Parole.',
      beginJournal: 'Commencer',
      signIn: 'Connexion',
      username: "Nom d'utilisateur",
      firstName: 'Prénom',
      optional: 'Optionnel',
      password: 'Mot de passe',
      passwordRegisterLabel: 'Mot de passe (12 caractères minimum)',
      passwordPlaceholder: 'Choisissez une phrase secrète de 12+ caractères',
      birthDateLabel: 'Date de naissance (adapte la voix pastorale à votre saison de vie)',
      personaQuickLabel: 'Style du Pasteur (Ton de départ)',
      customStyleLabel: 'Ou décrivez librement comment vous voulez qu’il vous parle',
      customStylePlaceholder:
        'Ex. : Parle-moi avec douceur et proverbes malgaches, reste bref le matin avant le travail, ou prie avec moi pour mes examens…',
      languageLabel: 'Langue',
      reminderTimeLabel: 'Heure du rappel quotidien',
      reminderLevelLabel: 'Niveau de rappel',
      openingJournal: 'Ouverture du journal…',
      signInCta: "Se connecter à Mofon'Aina",
      preparingJournal: 'Préparation de votre journal…',
      openTodaysMana: 'Ouvrir le Mana du jour',
      signInError: 'Connexion impossible. Vérifiez vos identifiants.',
      registerError: 'Impossible de créer le compte.',
    },
    today: {
      openConversation: 'Ouvrir la conversation avec le Pasteur',
      preparingMana: 'Préparation du Mana du jour…',
      noManaYet: "Le Mana Isan'andro d'aujourd'hui n'est pas encore disponible.",
      checkAgain: 'Réessayer',
      switchToCandlelight: 'Passer en mode Veillée',
      switchToParchment: 'Passer en mode Parchemin',
      preferencesTitle: 'Préférences du Journal',
      personaBaseLabel: 'Ton de base du Pasteur',
      customStyleFreeLabel: 'Style personnalisé (Texte libre)',
      customStylePlaceholder:
        'Écrivez ce que vous souhaitez — ex. : méditations courtes le matin, douceur, prières pour la famille ou les études…',
      preferredLanguageLabel: 'Langue préférée',
      savePreferences: 'Enregistrer les préférences',
      preferencesSaved: 'Préférences enregistrées.',
      preferencesError: "Impossible d'enregistrer les préférences.",
      testFocusLock: 'Tester le Mode Recueillement',
      adaptedForKid: 'Adapté pour les Enfants (<13)',
      adaptedForTeen: 'Adapté pour les Ados (13–17)',
      viewOriginalMana: 'Voir le texte original',
      viewAdaptedMana: 'Revenir à la version adaptée',
    },
    pastor: {
      dialogueHeading: 'Dialogue Pastoral',
      finishAndSave: 'Terminer & Enregistrer',
      saving: 'Enregistrement…',
      queuedOffline: 'En file hors ligne',
      openingConversation: 'Ouverture de votre échange…',
      composerPlaceholder: 'Écrivez votre réflexion…',
      sendAriaLabel: 'Envoyer la réflexion',
      starterChip1: 'Ce verset rejoint une inquiétude que je porte cette semaine.',
      starterChip2: 'Aide-moi à trouver un pas concret à vivre aujourd’hui.',
    },
    journal: {
      eyebrow: 'Journal Spirituel',
      title: 'Cartes Résumés',
      subtitle:
        'Vos leçons, pas concrets et prières enregistrés. Touchez une carte pour relire tout l’échange de ce jour.',
      emptyHeading: 'Votre journal est prêt.',
      emptyCopyBefore: 'Terminez un échange avec votre Pasteur puis appuyez sur ',
      emptyCopyHighlight: 'Terminer & Enregistrer',
      emptyCopyAfter: ' pour archiver votre première carte.',
      coreTakeaway: 'Leçon Essentielle',
      todaysStep: "Pas d'Aujourd'hui",
      tapToReadArchive: "Touchez pour relire l'échange archivé",
    },
    game: {
      eyebrow: 'Mémoire Biblique',
      title: 'Jeu des Versets',
      level1: 'Niveau 1 : Choix',
      level2: 'Niveau 2 : Tuiles',
      level3: 'Niveau 3 : Rappel',
      levelPrefix: 'Niveau',
      emptyDeck: "Lisez d'abord le Mana du jour pour débloquer des versets.",
      tapWordsOrder: 'Touchez les mots dans le bon ordre pour remplir les blancs',
      reset: 'Réinitialiser',
      checkVerse: 'Vérifier le Verset',
      recallHint: 'Saisissez les mots manquants (accents et majuscules tolérés)',
      blankLabel: 'Blanc',
      wordPlaceholder: 'Mot',
      verifyRecall: 'Vérifier',
      nextVerse: 'Verset Suivant',
      wellRemembered: 'Bravo ! +{score} points de maîtrise.',
      wrongChoice: 'Ce n’est pas ce mot — relisez le contexte et réessayez.',
      wrongTiles: 'Certaines tuiles ne sont pas à leur place. Touchez un blanc rempli pour le retirer.',
      wrongRecall: 'Presque ! Vérifiez les mots encore soulignés et réessayez.',
    },
  },

  en: {
    tabs: {
      today: 'Today',
      pastor: 'Pastor',
      journal: 'Journal',
      game: 'Game',
    },
    common: {
      close: 'Close',
      loading: 'Loading…',
      save: 'Save',
      signOut: 'Sign Out',
      offlineReading: 'Reading offline from your local parchment archive.',
      offlinePastorNotice:
        'Offline — Pastor will reply and sync your card as soon as you reconnect.',
      offlineFinishNotice:
        'Offline — Your Summary Card will be generated and saved once reconnected.',
      syncingPending: 'Syncing {count} queued reflection(s)…',
      you: 'You',
      pastor: 'Pastor',
      daysSingular: 'Day',
      daysPlural: 'Days',
      graceAvailable: '{count} Grace Day(s) available',
      pts: 'pts',
    },
    personas: {
      BRO: {
        title: 'Big Brother / Friend',
        short: 'Big Brother',
        desc: 'Grounded, direct, and encouraging like a close older brother.',
      },
      SHEPHERD: {
        title: 'Warm Shepherd',
        short: 'Warm Shepherd',
        desc: 'Gentle, patient, comforting, and restorative.',
      },
      COACH: {
        title: 'Direct Study Coach',
        short: 'Direct Coach',
        desc: 'Clear, practical, and focused on daily obedience.',
      },
    },
    reminders: {
      level1Title: 'Gentle Notification',
      level1Desc: 'A quiet daily nudge at your chosen time.',
      level2Title: 'Persistent Alarm',
      level2Desc: 'Stays visible until you open today’s devotional.',
      level3Title: 'In-App Focus Lock',
      level3Desc: 'Keeps the app focused on Today + 1 Pastor turn before unlocking other tabs.',
    },
    ageTiers: {
      label: 'Age calibration:',
      KID: 'Kids (<13) — simple, warm, joyful examples',
      TEEN: 'Teens (13–17) — authentic, relatable faith',
      ADULT: 'Adults (18+) — depth, stewardship, and daily endurance',
    },
    focusLock: {
      heading: 'Quiet Time Focus',
      copy: "Quiet Time Focus — Complete today's reading and 1 reflection turn to unlock the rest of the app.",
      stepReading: "Today's Reading",
      stepReflection: '1 Pastor Reflection',
    },
    onboarding: {
      subtitle:
        'A quiet daily table for scripture reading, pastoral reflection, and verse remembrance.',
      beginJournal: 'Begin Journal',
      signIn: 'Sign In',
      username: 'Username',
      firstName: 'First Name',
      optional: 'Optional',
      password: 'Password',
      passwordRegisterLabel: 'Password (minimum 12 characters)',
      passwordPlaceholder: 'Use a memorable phrase of 12+ characters',
      birthDateLabel: 'Birth Date (adapts pastoral voice to your season of life)',
      personaQuickLabel: 'Pastor Persona (Quick Starting Tone)',
      customStyleLabel: 'Or Write How You Want Your Pastor to Speak',
      customStylePlaceholder:
        'e.g. Speak like a calm mentor using Malagasy proverbs, keep mornings brief, or help me pray through work and exam stress…',
      languageLabel: 'Language',
      reminderTimeLabel: 'Daily Reminder Time',
      reminderLevelLabel: 'Discipline Reminder Level',
      openingJournal: 'Opening journal…',
      signInCta: "Sign In to Mofon'Aina",
      preparingJournal: 'Preparing your journal…',
      openTodaysMana: "Open Today's Mana",
      signInError: 'Unable to sign in. Check your username and password.',
      registerError: 'Unable to create account.',
    },
    today: {
      openConversation: 'Open Conversation with Pastor',
      preparingMana: "Preparing today's Mana…",
      noManaYet: "Today's Mana Isan'andro has not arrived yet.",
      checkAgain: 'Check Again',
      switchToCandlelight: 'Switch to Candlelight mode',
      switchToParchment: 'Switch to Parchment mode',
      preferencesTitle: 'Journal Preferences',
      personaBaseLabel: 'Pastor Persona (Base Tone)',
      customStyleFreeLabel: 'Custom Pastor Style (Free Text)',
      customStylePlaceholder:
        'Write what you want — e.g. gentle Malagasy proverbs, short morning devotionals, praying over family or studies…',
      preferredLanguageLabel: 'Preferred Language',
      savePreferences: 'Save Preferences',
      preferencesSaved: 'Preferences saved.',
      preferencesError: 'Unable to save settings.',
      testFocusLock: 'Test Quiet Time Focus Lock',
      adaptedForKid: 'Adapted for Kids (<13)',
      adaptedForTeen: 'Adapted for Teens (13–17)',
      viewOriginalMana: 'Read original Mana',
      viewAdaptedMana: 'Back to adapted version',
    },
    pastor: {
      dialogueHeading: 'Pastoral Dialogue',
      finishAndSave: 'Finish & Save Card',
      saving: 'Saving…',
      queuedOffline: 'Queued offline',
      openingConversation: 'Opening your quiet conversation…',
      composerPlaceholder: 'Write your reflection…',
      sendAriaLabel: 'Send reflection',
      starterChip1: 'This passage meets something heavy I am carrying this week.',
      starterChip2: 'Help me turn this scripture into one concrete step today.',
    },
    journal: {
      eyebrow: 'Spiritual Journal',
      title: 'Summary Cards',
      subtitle:
        "Your saved takeaways, practical steps, and prayers. Tap any card to revisit that day's conversation.",
      emptyHeading: 'Your journal pages are ready.',
      emptyCopyBefore: 'Complete a reflection with your Pastor and tap ',
      emptyCopyHighlight: 'Finish & Save Card',
      emptyCopyAfter: ' to archive your first takeaway.',
      coreTakeaway: 'Core Takeaway',
      todaysStep: "Today's Step",
      tapToReadArchive: 'Tap to read archived conversation',
    },
    game: {
      eyebrow: 'Scripture Memory',
      title: 'Verse Recall',
      level1: 'Level 1: Choice',
      level2: 'Level 2: Tiles',
      level3: 'Level 3: Recall',
      levelPrefix: 'Level',
      emptyDeck: "Read today's Mana first to unlock verses in your recall deck.",
      tapWordsOrder: 'Tap words in order to fill the blanks',
      reset: 'Reset',
      checkVerse: 'Check Verse',
      recallHint: 'Type the missing words (accents & capitalization are forgiven)',
      blankLabel: 'Blank',
      wordPlaceholder: 'Word',
      verifyRecall: 'Verify Recall',
      nextVerse: 'Next Verse',
      wellRemembered: 'Well remembered! +{score} mastery points.',
      wrongChoice: 'Not quite that word — read the surrounding verse and try again.',
      wrongTiles: 'Some tiles are in the wrong blank. Tap any filled blank to swap it.',
      wrongRecall: 'Close! Double-check the remaining underlined word(s) and try again.',
    },
  },
};

export const LOCALE_MAP: Record<PreferredLanguage, string> = {
  mg: 'mg-MG',
  fr: 'fr-FR',
  en: 'en-US',
};

export const LANGUAGE_OPTIONS: Array<{ code: PreferredLanguage; short: string; label: string }> = [
  { code: 'mg', short: 'MG', label: 'Malagasy' },
  { code: 'fr', short: 'FR', label: 'Français' },
  { code: 'en', short: 'EN', label: 'English' },
];
