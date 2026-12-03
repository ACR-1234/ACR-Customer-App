# ACR Auto Car Repair — Android app

Customer app for Auto Car Repair (ACR). Customers use it to book services, add their cars, track repairs, raise insurance claims, request roadside help (jump start, roadside assistance, towing) and buy accessories.

- **App ID:** `in.autocarrepair.customer`  (permanent once published — change it now if you want a different one, in `capacitor.config.json` and `android/app/build.gradle`)
- **Built with:** Capacitor 8 (Android target SDK 36, minimum Android 7.0 / SDK 24)
- **The app runs fully offline from the phone.** The web app is bundled inside it, and nothing is loaded from a website.

```
web-src/index.html      ← the app itself (edit this)
www/                    ← generated copy used in the Android build (live mode, local fonts)
android/                ← native Android project (open in Android Studio)
brand/                  ← refreshed ACR logo, app icon SVGs + original logo
store-listing/          ← Play Store icon, feature graphic, screenshots, listing text, privacy policy
tools/                  ← build_www.py (web → www), make_assets.py (icons, splash, store graphics)
.github/workflows/      ← cloud build: debug APK + signed .aab
```

---

## 1. App config (already filled in)

Open `web-src/index.html` and edit the block at the top of the script:

```js
const CONFIG={
  demo:true,          // leave as is — the Android build switches this to false automatically
  helpline:'+91 92055 13001',
  whatsapp:'919205513001' // country code, no + or spaces
};
```

In the Android build (live mode):
- A new customer sees a short sign-up (name, mobile), then adds their car.
- Bookings, SOS requests and accessory orders are saved on the phone **and** handed to ACR as a pre-filled WhatsApp message to the `whatsapp` number. Requests go to WhatsApp +91 92055 13001 — make sure that number is on WhatsApp Business and monitored by the CRM team.

---

## 2. Build the app

### Option A — in the cloud with GitHub (no Android Studio needed)
1. Create a **private** GitHub repository and upload this whole folder (not `node_modules`).
2. Create an upload key once (see §3) and add these repository secrets (*Settings → Secrets and variables → Actions*):
   - `ACR_KEYSTORE_BASE64`: the keystore file as base64 (`base64 -w0 acr-upload.jks`)
   - `ACR_KEYSTORE_PASSWORD`
   - `ACR_KEY_ALIAS`: e.g. `acr-upload`
   - `ACR_KEY_PASSWORD`
3. Go to *Actions → Build Android app → Run workflow*.
4. Download from the run page:
   - **acr-debug-apk**: install on test phones
   - **acr-release-aab**: upload to Google Play

### Option B — Android Studio on a PC
1. Install Node 22, Python 3 and Android Studio.
2. In this folder run `npm install`, then `npm run sync`.
3. `npm run open` (or open the `android` folder in Android Studio).
4. *Build → Generate Signed App Bundle / APK → Android App Bundle*, and choose your upload key.

After every change to `web-src/index.html`, run `npm run sync` again.

---

## 3. Create the upload key (once, keep it safe)

```bash
keytool -genkeypair -v -keystore acr-upload.jks -alias acr-upload \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=Auto Car Repair, O=Autoginie Services Pvt Ltd, C=IN"
```

Store the `.jks` file and its passwords somewhere safe (a password manager). Never commit them. For local Android Studio builds you can instead create `android/keystore.properties`:

```
storeFile=/full/path/to/acr-upload.jks
storePassword=...
keyAlias=acr-upload
keyPassword=...
```

Google Play App Signing holds the real app-signing key. If the upload key is lost, it can be reset through Play Console support.

---

## 4. Publish on Google Play

1. **Developer account:** <https://play.google.com/console>. Register as an **organisation** (Autoginie Services Pvt. Ltd.). This needs a D-U-N-S number and a one-time registration fee. Personal accounts must run a closed test with a group of testers for a set period before production. Check the current rules in Play Console.
2. **Create app:** name "ACR Auto Car Repair", type App, Free.
3. **Store listing:** copy the text from `store-listing/play-store-listing.md` and upload the icon, feature graphic and screenshots from `store-listing/`.
4. **Privacy policy:** publish `store-listing/privacy-policy.html` on the website (e.g. `autocarrepair.in/privacy-policy`) and paste the URL. Set the effective date first.
5. **App content:** Data safety (answers in the listing file), content rating questionnaire, target audience 18+, ads = none. For app access, choose "no login needed", because sign-up is local.
6. **Release:** upload the `.aab` to *Internal testing*, test on real phones, then promote to *Production*. Google's first review usually takes a few days.
7. **Updates:** raise `versionCode` (and `versionName`) in `android/app/build.gradle` for every new upload.

---

## 5. What still needs ACR's systems

The app works on its own, but these parts need a link to ACR's workshop/CRM software (an API) to be fully live:

| Feature | Today | With an API |
|---|---|---|
| Bookings / SOS / orders | Saved on phone + sent to ACR via WhatsApp | Created directly as CRM leads / job cards |
| Live repair tracker | Shows "Booked" until updated | Status updates from the job card at each stage |
| Service history & invoices | Empty for new customers (sample data only in the web preview) | Pulled from billing by mobile number |
| Login | Local sign-up | OTP login on the mobile number |
| Payments | Pay at workshop / UPI offline | Payment gateway (Razorpay, PayU, etc.) |
| SOS location | Typed by the customer | GPS via `@capacitor/geolocation` |
| Reminders | In-app alerts | Push notifications via Firebase |
