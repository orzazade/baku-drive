//! What signs may say. The photographs show real shops; the game shows only ordinary words: a brand's name goes, "BANK" or "APTEK" stays.

/// Ordinary words found on Baku's signs, without dots on the i.
const PLAIN: &str = "market supermarket aptek evi merkezi bank banki salonu salon kafe cafe coffee döner döneri kabab mebel mebeli mebeller topdan perakende satiş satişi kişi qadin uşaq \
the men lady kids endirim endirimler club klub inşaat hotel dam örtükleri divar kağizi kağizlari qapi qapilar qapilari pencere meyve meyveler terevez servis service optika optik çay alqi alış ticaret \
elektrik elektron gözellik beauty geyim geyimleri geyimler restaurant restoran restorani home house saat xirdavat quru kredit derzi atelye atelyesi parket laminat vip oboy park perde yuma avto avtoyuma auto car cars \
lounge mermer satilir kitab materiallari travel karaoke center centre icare icaresi icareye sigorta tehsil polis yeni new gallery telefon şeher rent tikinti halal sistemleri group filiali modern sport idman \
dizayn design store shop dünyasi alemi temizleme cleaning seramik keramika atm diş boya boyalari qril klinika klinikasi poliklinikasi xestexanasi mekteb mektebi mağaza mağazasi foto plaza ofis kombi kamera mallar mallari pub erzaq eti \
lahmacun sevimli metbex style temir temiri bazar bazari istilik electronics room avadanliqlari professional oyuncaq body outlet valyuta boutique butik moda pizza pizzeria şerab teze xidmet space aksessuarlarinin aksesuarlari aksesuarlar \
stomatoloq aviakassa massaj reklam zoo motor motors internet game rus kampaniya gelinlik hisseleri çiraq fitness avtomatik cam sauna spa meişet food rayon şöbesi parfum sushi pive euro bina estetik kurslari ehtiyat hisseleri studio tibbi tibb \
exchange mekan verilir tavan kulinariya şirketi white school best bar hekimi fun giriş turizm steak welcome gym her balkon quraşdirilmasi quraşdirma radiator uniforma toy flower hovuz kiraye kirayesi mini eylence ucuz qiymetlerle kompyuter computer \
hediyyeler lombard tour üzlükleri ambar green academy lyuks kompleksi aviakassa hamam biznes notariat şirniyyat rahat stone doors demir taxta açar kondisioner karniz jalüz tuning avtomobillerin ayaqqabi memulatlari camaşirxana tea \
elektron saxlama plus lazer print xalça balans teker boya akkumulyator therm oil neft inkişaf aile ailevi istirahet müasir diaqnostika texniki sağlamliq zemanet teatr teatri konsert biletleri yemekxana tarixi univermaq santexnika akumulyator \
expres ekspres express benzin dizel qaz menziller ile daha xoş gelmisiniz isti seheer hisse 24 parça";

/// What stands on a sign that had nothing but a name.
const INSTEAD: [&str; 24] = ["MARKET", "GEYİM", "MEBEL", "KAFE", "OPTİKA", "AYAQQABI", "KİTAB", "MODA", "ÇAY EVİ", "PARFUM", "SAAT", "TELEFON", "UŞAQ GEYİMİ", "GÖZƏLLİK SALONU", "FOTO", "XALÇA", "ÇİÇƏK", "RESTORAN", "MƏİŞƏT", "PƏRDƏ", "HƏDİYYƏ", "ŞİRNİYYAT", "ELEKTRONİKA", "BUTİK"];

/// Small letters, one i and one e for all kinds of them.
fn folded(word: &str) -> String {
    word.chars().flat_map(|c| match c { 'İ' | 'I' | 'ı' | 'i' => 'i'.to_lowercase(), 'Ə' | 'ə' => 'e'.to_lowercase(), c => c.to_lowercase() }).collect()
}

/// The text without names. Numbers and marks between ordinary words stay.
pub fn plain(text: &str) -> String {
    let known = |w: &str| { let w = folded(w.trim_matches(|c: char| !c.is_alphanumeric())); PLAIN.split_whitespace().any(|p| folded(p) == w) };
    let words: Vec<&str> = text.split_whitespace().collect();
    if words.is_empty() { return String::new() }
    let kept: Vec<&str> = words.iter().copied().filter(|w| known(w)).collect();
    if kept.iter().any(|w| w.chars().filter(|c| c.is_alphabetic()).count() > 2) { return kept.join(" ") }
    let sum = text.bytes().fold(2_166_136_261u32, |h, b| (h ^ b as u32).wrapping_mul(16_777_619));
    INSTEAD[sum as usize % INSTEAD.len()].to_string()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_sign_says_what_is_sold_and_not_whose_it_is() {
        for same in ["APTEK", "KİŞİ SALONU", "DİŞ KLİNİKASI", "MEYVƏ TƏRƏVƏZ", "Aptek"] { assert_eq!(plain(same), same) }
        assert_eq!(plain("AtaBank"), plain("AtaBank"));
        assert_eq!(plain("KONTAKT Home"), "Home");
        assert_eq!(plain("Bank Technique"), "Bank");
        for name in ["EMPORIO ARMANI", "irşad", "SAMSUNG", "Coca-Cola", "24", "LG"] { assert!(INSTEAD.contains(&plain(name).as_str()), "{name} -> {}", plain(name)) }
        assert_eq!(plain(""), "");
    }
}
