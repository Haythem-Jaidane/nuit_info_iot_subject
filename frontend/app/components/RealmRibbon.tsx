const REALMS = [
  {
    name: "Earth",
    note: "DSCOVR",
    src: "/assets/earth-s-city-lights-by-dmsp-1994.jpg",
    alt: "Earth at night, traced by city lights",
  },
  {
    name: "Orbit",
    note: "ISS",
    src: "/assets/sts-135-final-flyaround-of-iss-1.jpg",
    alt: "The International Space Station above Earth",
  },
  {
    name: "Moon",
    note: "Surveyor 3",
    src: "/assets/surface-of-the-moon-as-seen-by.jpg",
    alt: "The cratered surface of the Moon",
  },
  {
    name: "Mars",
    note: "Korolev",
    src: "/assets/perspective-view-of-korolev-crater.jpg",
    alt: "An ice-filled crater on Mars",
  },
  {
    name: "Deep space",
    note: "Europa",
    src: "/assets/pia19048-realistic-color-europa-mosaic-original.jpg",
    alt: "The cracked icy surface of Europa",
  },
];

export default function RealmRibbon() {
  return (
    <div className="realm-ribbon" aria-label="Realms in this simulation">
      {REALMS.map((realm) => (
        <figure className="realm-chip" key={realm.name}>
          {realm.name === "Earth" ? (
            <video autoPlay muted loop playsInline poster="/assets/dscovr-epic-earth-rotation-poster.jpg" aria-label="Earth rotating, seen by DSCOVR">
              <source src="/assets/dscovr-epic-earth-rotation.webm" type="video/webm" />
            </video>
          ) : (
            <img src={realm.src} alt={realm.alt} width={640} height={360} loading="lazy" />
          )}
          <figcaption>
            <strong>{realm.name}</strong>
            <span>{realm.note}</span>
          </figcaption>
        </figure>
      ))}
    </div>
  );
}
