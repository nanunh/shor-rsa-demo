# RSA isn't broken. But the deadline to replace it just got closer.

**Technical Brief, 6 December 2026.** For security, IT and architecture teams. This is a living document: it will be updated as facts are confirmed, and the commit history shows every change. It is the technical companion to the [Executive Brief published on LinkedIn](https://www.linkedin.com/pulse/executive-brief-what-rsa-rumours-mean-your-nanu-swamy-ypwrc/), the short version for leadership, and gives the detail behind it.

![Status board: cracking RSA-2048 with today's computers is not possible; cracking RSA with quantum computers is not possible today; there is no evidence that anyone has cracked RSA with a new mathematical shortcut; a weakness in 256-bit elliptic-curve encryption is suspected but not confirmed.](../images/status-board.png)

For the past few weeks, rumours have been circulating that RSA, one of the encryption systems the internet's security is built on, has been cracked. But so far, nobody has picked the internet's locks. There is no evidence that RSA-2048, RSA with the 2048-bit keys most systems use today, has been broken, either by a quantum computer or by AI or by any other method.

But something real did happen. In early December the US government, citing cryptographic discoveries disclosed by AI companies, told the operators of its most sensitive systems to move to post-quantum encryption now. Post-quantum encryption is a new generation of encryption designed to stay secure against both today's computers and the quantum computers of the future. This brief sets out the evidence, explains how RSA could be broken and what is possible today, and gives a prioritised action plan.

**How to read the labels.** Each important claim carries one of four labels:

| Label | Meaning |
|---|---|
| **[Confirmed]** | An official statement, a published paper or a demonstrated result |
| **[Reported]** | A credible press report or company claim that has not been independently verified |
| **[Speculation]** | An expert's interpretation, which may turn out to be wrong |
| **[Our estimate]** | Our own arithmetic or reasoning, shown in full |

## Contents

1. [Bottom line](#1-bottom-line)
2. [Rumours and facts](#2-rumours-and-facts)
3. [Why encryption works](#3-why-encryption-works)
4. [How Shor's algorithm breaks RSA](#4-how-shors-algorithm-breaks-rsa)
5. [Can a quantum computer do it today?](#5-can-a-quantum-computer-do-it-today)
6. [The RSA-896 break](#6-the-rsa-896-break)
7. [The suspected elliptic-curve weakness](#7-the-suspected-elliptic-curve-weakness)
8. [Why act now](#8-why-act-now)
9. [Action plan](#9-action-plan)
10. [The replacements](#10-the-replacements)
11. [Try the demo](#11-try-the-demo)
12. [Sources](#12-sources)

## 1. Bottom line

- **RSA-2048 has not been broken in public.** No result, whether from a quantum computer or from AI or from ordinary computers, has produced the secret factors of a 2048-bit RSA key. **[Reported]** Sources: [Financial Times report, via Decrypt](https://decrypt.co/384540/your-coins-are-fine-openai-and-anthropic-havent-broken-rsa-encryption); [Steve Weis on RSA-896](https://saweis.net/posts/rsa-896.html).
- **Something real was disclosed.** On 2 December a US government advisory said that AI companies had privately disclosed discoveries that affect cryptography in use today, and told national security systems to move to post-quantum cryptography immediately. **[Confirmed]** Sources: [The Record](https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance); [NPR](https://www.npr.org/2026/12/03/nx-s1-6063516/nsa-and-ai-companies-say-data-encryption-is-at-risk-heres-what-that-means).
- **The most likely target is 256-bit elliptic-curve encryption, not RSA,** and the attack may work on ordinary computers. This is how leading cryptographers read the advisory; the government has not said so. **[Speculation]** Source: [Filippo Valsorda, What to make of the advisory](https://words.filippo.io/nsa-advisory/).
- **Quantum computers cannot break RSA today,** but the gap is closing from both sides: researchers keep finding ways to break RSA with fewer qubits, and quantum computers keep getting bigger and more reliable. **[Confirmed]** Sources: [IBM and the University of Chicago](https://newsroom.ibm.com/2026-07-30-ibm-and-the-university-of-chicago-demonstrate-quantum-advantage,-establishing-trusted-quantum-computation-on-logical-circuits); [Sharma and Lau estimates](https://postquantum.com/security-pqc/ai-shor-circuits-rsa-secp256k1/); [Alice & Bob estimate](https://arxiv.org/pdf/2610.37839).

**Decision rule:** carry out the action plan in section 9 whatever the speculation turns out to be. Every item on it was already part of post-quantum planning. This month changed the deadline, not the destination.

## 2. Rumours and facts

Two separate stories were merged into one rumour. One was a set of theoretical research papers about the new post-quantum encryption. The other was a government warning about the encryption in use today.

| Date | What happened | Label | Source |
|---|---|---|---|
| Mid-November | Rumours spread that AI labs were "sitting on" a fast way to factor large numbers, which would break RSA. | Rumour | [Fortune](https://fortune.com/2026/12/01/elon-musk-rsa-encryption-rumor-anthropic-claude-post-quantum-lattice-cryptography/), [Schneier](https://www.schneier.com/blog/archives/2026/11/will-ai-break-cryptography-this-week.html) |
| 25 November | Computer scientist Scott Aaronson wrote that he was "virtually certain", from multiple sources, that AI labs were sitting on cryptography "bombshells", but that he had seen no verified evidence of fast factoring; "a rumor is a rumor is a rumor". | [Reported] | [MIT Technology Review](https://www.technologyreview.com/2026/11/30/1150115/explain-ai-potential-threat-encryption/) |
| 28–29 November | Elon Musk replied "I've heard this from a few people" to a post claiming RSA-2048 had been cracked. No lab was named and no evidence was given. | Rumour | [Fortune](https://fortune.com/2026/12/01/elon-musk-rsa-encryption-rumor-anthropic-claude-post-quantum-lattice-cryptography/) |
| 30 November | Anthropic published theoretical results, found with the help of its AI model Claude, about quantum attacks on lattice cryptography, the family of methods the new post-quantum standards are built on. Anthropic said they had no practical consequences for today's systems. Germany's federal cybersecurity agency (BSI) told Reuters it was reviewing the RSA claims. | [Confirmed] (Anthropic); [Reported] (BSI) | [Anthropic](https://www.anthropic.com/news/discovering-cryptographic-weaknesses); [SC Media on the BSI review](https://www.scworld.com/brief/german-cybersecurity-agency-investigates-unverified-claims-regarding-rsa-2048-encryption) |
| 1 December | The security firm Trail of Bits said that RSA, elliptic-curve encryption and the common symmetric ciphers and hash functions were unaffected by those results. | [Confirmed] | [Trail of Bits](https://blog.trailofbits.com/2026/12/01/answering-your-questions-about-anthropics-lattice-cryptography-results/) |
| 2 December | A US government advisory said AI companies had disclosed discoveries affecting cryptography in use and told national security systems to migrate now. A joint statement the same day said the discoveries are "not an immediate and widespread threat". Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle publicly backed faster migration. | [Confirmed] | [The Record](https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance), [NPR](https://www.npr.org/2026/12/03/nx-s1-6063516/nsa-and-ai-companies-say-data-encryption-is-at-risk-heres-what-that-means), [The Hacker News](https://thehackernews.com/2026/12/nsa-urges-immediate-post-quantum.html) |
| 2 December | The Information reported that OpenAI had told its researchers not to use AI on factoring and discrete logarithms, the mathematical problems behind RSA and elliptic curves, and to keep cryptography research on a need-to-know basis. | [Reported] | [The Information](https://www.theinformation.com/articles/openai-tells-researchers-steer-clear-cryptography-breaking-math) |
| 2–3 December | Cloudflare's chief executive, Matthew Prince, wrote "Assume anything that uses RSA or Elliptic Curve cryptography", and later "We're not doomed… but this is no longer a drill". Bitcoin, which relies on elliptic curves, fell by 12–14% (reports differ). | [Reported] | [Gizmodo](https://gizmodo.com/cloudflare-ceo-sparks-massive-crypto-sell-off-with-encryption-warning-2000848670) |
| 3 December | The Financial Times, citing people familiar with the matter, reported that the discoveries by OpenAI and Anthropic did not break RSA-2048. | [Reported] | [Decrypt, citing the Financial Times](https://decrypt.co/384540/your-coins-are-fine-openai-and-anthropic-havent-broken-rsa-encryption) |

**The one test that settles it.** An RSA key is built by multiplying two secret prime numbers together, and breaking the key means recovering those two primes. Anyone who had broken RSA-2048 could prove it in seconds by publishing the two primes behind the public 2048-bit RSA challenge number. Nobody has published such a shortcut, or those primes.

## 3. Why encryption works

Public-key encryption gives each user a pair of keys. The public key can be shared with anyone, and others use it to encrypt messages for that user or to check that user's signatures. The private key is kept secret, and the owner uses it to decrypt those messages and to create signatures. In RSA, the two keys are linked through two large secret prime numbers. The primes are multiplied together to make a very large number, which is published as part of the public key, and the private key can only be calculated by someone who knows the two primes. RSA's security therefore rests on a single assumption: that nobody can work out the two primes from their product. Elliptic-curve encryption uses the same idea of a public and a private key, but its security rests on a different hard problem, known as the elliptic-curve discrete logarithm.

The assumption holds because multiplying and factoring involve very different amounts of work. Multiplying two primes together, and using the keys to encrypt, decrypt or sign, takes work that grows slowly as the keys get longer. Mathematicians call this polynomial growth: when the key doubles in length, the work grows only by a fixed factor, such as four or eight times. Factoring the product back into its two primes is a different matter. With the best methods known, the work grows so quickly that every extra bit of key length makes the attacker's job substantially harder. As a result, a 2048-bit key is about four billion times harder to break than a 1024-bit key, even though it is only twice as long.

There are two fundamentally different ways an attacker could break this kind of encryption, and they call for different resources and different defences:

| Way of breaking the encryption | What the attacker needs | How defenders respond |
|---|---|---|
| More computing power, using the methods already known | Very large amounts of ordinary computing hardware, such as thousands of graphics processors in a data centre, as in the [RSA-896 break](#6-the-rsa-896-break). Progress is slow and expensive: computers 1,000 times faster gain the attacker only about 10 bits of key length. | Use longer keys. |
| A new method that changes the mathematics | Either a large, reliable quantum computer running Shor's algorithm, or a new mathematical shortcut that runs on ordinary computers, possibly one found with the help of AI. Once such a method exists, the old estimates of how long a key stays safe no longer apply. | Move to a different kind of encryption. |

This month's warnings are about the second way: a possible new method, not simply more computing power.

## 4. How Shor's algorithm breaks RSA

In 1994 Peter Shor showed that a quantum computer could break RSA. He did not attack RSA directly. Instead he used an older result (Gary Miller, 1976): factoring a number can be turned into finding how long a repeating pattern is, a length called the **cycle length** (mathematicians call it the *order*). Shor's contribution was showing that a quantum computer can find the cycle length quickly.

### The cycle length, with small numbers

"x mod n" means the remainder after dividing x by n. For example, 49 mod 15 = 4, because 49 = 3 × 15 + 4.

Take n = 15 and a = 7. Start with 1 and keep multiplying by 7, and after each multiplication keep only the remainder after dividing by 15. In other words, we calculate 7<sup>x</sup> mod 15 for x = 0, 1, 2 and so on. The powers of 7 themselves quickly become huge (7<sup>8</sup> is already 5,764,801), but we never have to calculate them in full: to get the next value, we simply multiply the previous remainder by 7 and take the remainder after dividing by 15 again. For example, after 4 comes 4 × 7 = 28, and 28 mod 15 = 13. Because every number stays small, the calculation remains fast even for real RSA keys:

Each row of the table below shows one power of 7, how many whole times 15 goes into it, and the remainder that is left over. The last column shows the shortcut, which gives the same remainder without ever calculating the large power:

| x | 7<sup>x</sup> | Whole times 15 goes into it | Remainder (7<sup>x</sup> mod 15) | Shortcut: previous remainder × 7, then mod 15 |
|---|---|---|---|---|
| 0 | 1 | 0 | **1** | Start with 1 |
| 1 | 7 | 0 | **7** | 1 × 7 = 7, and 7 mod 15 = 7 |
| 2 | 49 | 3 | **4** | 7 × 7 = 49, and 49 mod 15 = 4 |
| 3 | 343 | 22 | **13** | 4 × 7 = 28, and 28 mod 15 = 13 |
| 4 | 2,401 | 160 | **1** | 13 × 7 = 91, and 91 mod 15 = 1 |
| 5 | 16,807 | 1,120 | **7** | 1 × 7 = 7, and 7 mod 15 = 7 |
| 6 | 117,649 | 7,843 | **4** | 7 × 7 = 49, and 49 mod 15 = 4 |
| 7 | 823,543 | 54,902 | **13** | 4 × 7 = 28, and 28 mod 15 = 13 |
| 8 | 5,764,801 | 384,320 | **1** | 13 × 7 = 91, and 91 mod 15 = 1 |
| 9 | 40,353,607 | 2,690,240 | **7** | 1 × 7 = 7, and 7 mod 15 = 7 |

Reading down the remainder column, the values run 1, 7, 4, 13 and then return to 1, after which the same four values repeat for ever. The shortcut column shows why: each remainder is calculated only from the one before it, so as soon as a remainder comes back (here, the 1 at x = 4), every remainder after it must repeat in the same order. A repeat is also guaranteed to happen, because there are only 15 possible remainders. The number of steps the sequence takes to return to 1 is the **cycle length**, so here the **cycle length is r = 4**.

### Why the cycle length gives away the factors

Knowing the cycle length does not just bring us closer to the two secret primes: it lets us extract both of them exactly, with a few quick calculations. The idea is to use r to build two helper numbers, each of which hides one of the primes.

If a<sup>r</sup> mod n = 1, then a<sup>r</sup> − 1 is an exact multiple of n. When r is even, a<sup>r</sup> − 1 can be written as the product of two helper numbers, (a<sup>r/2</sup> − 1) × (a<sup>r/2</sup> + 1). Their product is a multiple of n, but usually neither helper number is a multiple of n on its own. That can only happen if one helper contains the prime p and the other contains the prime q. A greatest-common-divisor (gcd) calculation, which finds the largest number that divides two numbers exactly and is fast even for enormous numbers, then pulls each prime out.

**Worked example with the numbers from the table above:** n = 15 (which is 3 × 5, although the attacker does not know that), a = 7 and the cycle length r = 4:

1. **Compute a<sup>r/2</sup> mod n.** Here r/2 = 2, and the table already gives the answer: in the row x = 2, 7<sup>2</sup> = 49, 15 goes into 49 three whole times, and the remainder is **4**.
2. **Build the two helper numbers.** 4 − 1 = **3**, and 4 + 1 = **5**.
3. **Check that their product is a multiple of n.** 3 × 5 = 15, which is 1 × 15 exactly. Neither 3 nor 5 is a multiple of 15 on its own, so each must contain one of its primes.
4. **Find the first prime with a gcd.** gcd(3, 15): 15 = 5 × 3 with nothing left over, so the gcd is **3**.
5. **Find the second prime with a gcd.** gcd(5, 15): 15 = 3 × 5 with nothing left over, so the gcd is **5**.
6. **Check.** 3 × 5 = 15. Both secret primes have been recovered, and from them the private key can be calculated directly.

With such small numbers the helper numbers happen to be the primes themselves. With real keys they are much larger than the primes, and the gcd step is what extracts them, as the next table shows.

The same steps work for any key:

| Example | a<sup>r/2</sup> mod n | The factors |
|---|---|---|
| n = 15, a = 7, r = 4 | 4 | gcd(3, 15) = 3 and gcd(5, 15) = 5 |
| n = 21, a = 2, r = 6 | 8 | gcd(7, 21) = 7 and gcd(9, 21) = 3 |
| n = 3233, a = 3, r = 260 | 794 | gcd(793, 3233) = 61 and gcd(795, 3233) = 53 |

The trick occasionally fails, for example when a<sup>r/2</sup> mod n equals n − 1. For n = 3233 and a = 2 the cycle length is 780 and 2<sup>390</sup> mod 3233 = 3232, so the calculation returns only 1 and 3233. Then you simply try another value of a. A randomly chosen a works at least half the time.

Every step except finding the cycle length is fast on a laptop, even for 2048-bit numbers. The catch is that for a real key the cycle length can be almost as large as the key itself, a number with hundreds of digits, so counting the steps one by one would take longer than the age of the universe. That counting is the one step the quantum computer replaces.

### How a quantum computer finds the cycle length

The same small example, n = 15 and a = 7, shows how it works:

1. **Prepare every input at once.** A register of 8 qubits is put into a combination ("superposition") of every value of x from 0 to 255 at the same time. A qubit is the quantum equivalent of a computer's working bit.
2. **Compute the pattern once.** A single run of a circuit pairs every x with its value of 7<sup>x</sup> mod 15.
3. **Measure the output.** Suppose the output reads 7. Only the x values that produce 7 are left: 1, 5, 9, 13 and so on up to 253. They form a comb of 64 evenly spaced teeth, exactly 4 apart. Reading x directly now would return one random tooth, which says nothing about the spacing.
4. **Apply the quantum Fourier transform.** This operation makes the teeth interfere with each other. For most output values their contributions cancel out, and they add up only at values that reveal the spacing: 0, 64, 128 and 192, each with probability 1/4.
5. **Read the answer.** Dividing the measured value by 256 gives a fraction whose denominator is the cycle length: 64/256 = 1/4, so r = 4. A reading of 128 gives only 1/2, a divisor of the cycle length, and a reading of 0 gives nothing, so the computer simply runs again.

![After measuring the output, the remaining x values form a comb of 64 teeth spaced 4 apart. After the quantum Fourier transform, only four outputs can appear: 0, 64, 128 and 192, each with probability one quarter.](../images/comb-to-peaks.png)

With the classic textbook key n = 3233 = 61 × 53 the principle is identical, but it needs 24 qubits, the cycle length is 260, and the peaks are slightly blurred, so a standard technique called continued fractions recovers the cycle length from the reading. The [demo](#11-try-the-demo) runs exactly this.

**Why it is fast.** A quantum computer does not "try every answer at once and read out the right one". A measurement only ever returns one result. The speed comes from interference, which makes the wrong answers cancel, and that only works because the hidden quantity is a repeating cycle. The work grows polynomially with the key size, which is why a large enough quantum computer would make RSA breakable.

## 5. Can a quantum computer do it today?

No, for both 1024-bit and 2048-bit keys.

![Breaking RSA-2048 needs about 1,450 reliable qubits and about 3 billion error-free operations. The best demonstrated machine has about 70 reliable qubits and has run about 2,400 operations.](../images/quantum-gap.png)

Researchers estimate that breaking a 2048-bit RSA key would need about 1,450 reliable qubits, meaning qubits whose errors are corrected while the computer runs, carrying out about 3 billion operations without a single uncorrected mistake ([Sharma and Lau, November 2026](https://postquantum.com/security-pqc/ai-shor-circuits-rsa-secp256k1/)). **[Confirmed: published estimate]** The best demonstrated machine, built by [IBM and the University of Chicago in July 2026](https://newsroom.ibm.com/2026-07-30-ibm-and-the-university-of-chicago-demonstrate-quantum-advantage,-establishing-trusted-quantum-computation-on-logical-circuits), ran on about 70 reliable qubits and completed about 2,400 operations in about 15 minutes. QuEra has [claimed 96 reliable qubits](https://www.quantum-expectations.com/answers/most-logical-qubits-quantum-computer). **[Confirmed / Reported]** The operation count is the harder gap: every one of the 3 billion operations must succeed, because one uncorrected error destroys the interference that reveals the cycle length.

For **1024-bit keys**, the number of qubits needed grows roughly in proportion to the key size and the number of operations roughly with its cube, so breaking one would need about 700 to 800 reliable qubits and a few hundred million operations. That is still about 100,000 times beyond what has been demonstrated. **[Our estimate]**

**The gap is closing from both sides.**

![Estimates of the physical qubits needed to break RSA-2048 fell from 20 million in 2019 to under 1 million in 2025, about 94,000 in May 2026 and 22,593 in October 2026.](../images/estimates-trend.png)

The estimates of what is needed keep falling: [Gidney and Ekerå (2019)](https://arxiv.org/abs/1905.09749), [Gidney (2025)](https://arxiv.org/abs/2505.15917), [Iceberg Quantum (2026)](https://postquantum.com/security-pqc/alice-bob-rsa-2048-cat-qubits/) and [Alice & Bob (2026)](https://arxiv.org/pdf/2610.37839). The 2026 figures describe hardware that does not exist yet: the Alice & Bob estimate, for example, assumes an error-correction cycle of one microsecond. Each estimate also assumes a different kind of hardware, so they are not directly comparable. Meanwhile, the machines themselves keep growing.

**What has actually been factored.** The largest number factored with Shor's algorithm on real quantum hardware is 21, in 2012. A 2019 attempt on 35 reportedly succeeded only about 14% of the time. **[Reported]** Sources: [The state of factoring on quantum computers](https://arxiv.org/html/2410.14397v1); [How many RSA keys have been broken with a quantum computer?](https://rosettaquantum.com/blog/how-many-rsa-keys-have-been-broken-with-a-quantum-computer-en/) Even those demonstrations used simplifications that only work when the answer is already known ([Smolin, Smith and Vargo, "Oversimplifying quantum factoring", *Nature*, 2013](https://www.nature.com/articles/nature12290)).

## 6. The RSA-896 break

The largest RSA key ever broken with ordinary computers is 896 bits long. It was broken in September 2026, and it shows where the real near-term risk lies: not with quantum computers, but with very large amounts of ordinary computing power.

**What was broken.** [RSA-896](https://en.wikipedia.org/wiki/RSA_numbers#RSA-896) is one of the [RSA challenge numbers](https://en.wikipedia.org/wiki/RSA_Factoring_Challenge), published by RSA Laboratories in 1991 as public test keys that belong to nobody. **[Our knowledge, not the source]** It has 270 decimal digits. On 19 September 2026, security researcher Stephen A. Weis factored it "with Claude" and [published its two 135-digit prime factors](https://saweis.net/posts/rsa-896.html). **[Confirmed]** We multiplied the published factors and checked them: they give an 896-bit, 270-digit number, and both pass a standard primality test. We have not compared the result with the official RSA-896 listing.

**How it was done.** Weis used the [General Number Field Sieve](https://en.wikipedia.org/wiki/General_number_field_sieve), the best known method for factoring large numbers on ordinary computers, through the open-source [CADO-NFS](https://cado-nfs.gitlabpages.inria.fr/) software. According to Weis, Claude ported the heaviest stages of that software to run on NVIDIA H100 graphics processors (GPUs), and "orchestrated running on a fleet of up to 2048 GPUs as a low-priority job during unused idle time between regular jobs" at Anthropic.

| Stage | What it does | Wall-clock time |
|---|---|---|
| Polynomial selection | Chooses the mathematical setup for the search (run on 128 machines) | 14.9 hours |
| Sieving | Searches for useful number relations on the GPUs: 37.8 billion found, 29.1 billion unique | 90.9 hours |
| Filtering | Removes duplicates and builds a matrix of about 1.48 billion rows and columns | 21.9 hours |
| Linear algebra | Solves that enormous matrix (Block Wiedemann method) | about 106 hours |
| Square root | Turns the solution into the two prime factors | 5.3 hours |
| **Total** | | **10.07 days, about 30 GPU-years of computing** |

**What it means.** In Weis's own words (two small typos in the original are corrected here):

> "This work did not meaningfully improve the runtime of the General Number Field Sieve (GNFS) algorithm." "It does not impact the security of deployed RSA-2048 keys." "However, it does demonstrate that RSA-1024 keys are vulnerable to many actors with data center-level fleets of GPUs."

The previous public record was [RSA-250](https://en.wikipedia.org/wiki/RSA_numbers#RSA-250), an 829-bit number factored in February 2020 using ordinary processors. **[Our knowledge, not the source]** So the step forward is mostly engineering: graphics processors and spare data-centre capacity, coordinated by an AI model, rather than a new mathematical method. The practical conclusion is that 1024-bit RSA keys are now within reach of large organisations and governments, which is why the action plan says to replace them.

**Open points.** Weis says that "more details will follow". His post gives two compute figures that it does not reconcile (about 30 GPU-years overall, against about 20 GPU-years for sieving alone), and it does not state a cost.

## 7. The suspected elliptic-curve weakness

Elliptic-curve encryption is the other main family of public-key encryption besides RSA. Its 256-bit versions are used almost everywhere:

| Version | Where it is used |
|---|---|
| [X25519](https://www.rfc-editor.org/rfc/rfc7748) | How most secure web (HTTPS) connections agree on their encryption keys |
| [Ed25519](https://www.rfc-editor.org/rfc/rfc8032) | The default key type for SSH, the standard way to log in to servers remotely, and many signing systems |
| [P-256](https://csrc.nist.gov/pubs/fips/186-5/final) | Many website certificates, login tokens (ES256), passkeys and hardware security modules |
| [secp256k1](https://www.secg.org/sec2-v2.pdf) | Bitcoin and many other cryptocurrencies |

**What is suspected.** The US government advisory does not name the affected algorithms. [Filippo Valsorda](https://words.filippo.io/nsa-advisory/), who maintains the cryptography libraries for the Go programming language, reads it as follows: **[Speculation]**

- Its first step asks organisations to make an inventory of elliptic curves *other than* P-384 and P-521, plus EdDSA, which points at the 256-bit curves above.
- RSA is not on that list. For new root certificates it recommends RSA with 3072-bit keys or the larger P-384 curve, and still allows RSA-2048 for older systems.
- It does not mention quantum hardware, so the attack probably runs on ordinary computers.
- "Not an immediate and widespread threat" may mean the attack is real but still expensive to run, so it is not yet widespread.

**The counter-arguments.**

- Cryptographer Nadim Kobeissi points out that the US government dropped P-256 from its approved list about ten years ago, and that "rediscovering a decade old cryptographic policy is not quite the same thing as discovering a cryptanalytic breakthrough" (quoted in [Better Stack's video](https://www.youtube.com/watch?v=NQruQGdaxL8)).
- Adam Back of Blockstream notes that the advisory's table of approved algorithms is dated October 2016 (also quoted in [Better Stack's video](https://www.youtube.com/watch?v=NQruQGdaxL8)).
- The [Bitcoin Security Consortium](https://bitcoinmagazine.com/news/bitcoin-security-consortium-valsorda) says that no public result shows a practical attack on Bitcoin's curve.

**Watch what organisations do, not only what they say.** [Google has announced](https://blog.google/security/keeping-https-connections-safe-in-chrome/) that its Chrome browser will stop trusting certificate authorities whose own certificates use P-256 keys from 15 March 2027, and [Cloudflare has brought forward](https://blog.cloudflare.com/project-quantum-leap/) its target for becoming fully post-quantum from 2029 to 2027. **[Confirmed]**

Elliptic curves would also fall to a large enough quantum computer: a [variant of Shor's algorithm](https://en.wikipedia.org/wiki/Shor%27s_algorithm) finds the hidden cycle length in the problem they rely on, and it needs fewer qubits than breaking RSA at a comparable security level.

## 8. Why act now

**Key exchange needs attention first.** Well-resourced attackers, such as state intelligence agencies, can quietly record large amounts of encrypted internet traffic today, even though they cannot read it yet, and store it until a new method lets them decrypt it later, a strategy known as **["harvest now, decrypt later"](https://en.wikipedia.org/wiki/Harvest_now,_decrypt_later)**. This means that any data that must stay secret for years, such as health records, financial data, contracts or government secrets, is already at risk. The part of a connection that can be recorded now and broken later is the key exchange, so that is where to start.

**Digital signatures come next.** A digital signature proves that a website, document or software update is genuine. A recording cannot be used to forge a signature later. But once an attack becomes public, anyone could forge signatures made with the broken method, including certificates, software updates and login tokens. So signatures need an inventory now and a planned migration.

**The deadlines are moving.**

| Date | What happens | Label |
|---|---|---|
| 15 March 2027 | Google's Chrome browser will stop trusting certificate authorities whose own certificates use P-256 keys ([Google](https://blog.google/security/keeping-https-connections-safe-in-chrome/)). | [Confirmed] |
| 2027 | Cloudflare, which carries a large share of the world's web traffic, aims to be fully post-quantum, two years earlier than planned ([Cloudflare](https://blog.cloudflare.com/project-quantum-leap/)). | [Confirmed] |
| 2030 | [NIST](https://csrc.nist.gov/pubs/ir/8547/ipd), the US standards body whose encryption standards are used worldwide, marks RSA and elliptic-curve encryption as outdated: still allowed, but no longer recommended. | [Confirmed] |
| 2035 | [NIST](https://csrc.nist.gov/pubs/ir/8547/ipd) stops allowing them altogether. | [Confirmed] |

## 9. Action plan

In order of priority. For the full method behind this table, step by step, see the [Migration Playbook](../PLAYBOOK.md).

| Priority | Area | What to do | Stopgap | Target |
|---|---|---|---|---|
| Now | Inventory | Find every use of RSA and elliptic-curve encryption: website certificates and servers, SSH keys, VPNs, software signing, login and API tokens (JWT, SAML, OIDC), hardware security modules, device firmware, and the systems partners and vendors run for you. Give each system an owner. | A spreadsheet is fine to start. | A maintained list of all cryptography in use. |
| Now | Web connections (TLS) | Confirm that hybrid post-quantum key exchange ([X25519MLKEM768](https://www.rfc-editor.org/rfc/rfc10024.txt)) is used end to end. Chrome and OpenSSL already use it by default, so check the equipment in between: load balancers, content delivery networks, proxies, internal services and older clients. | Hybrid stays safe as long as either half holds. | Hybrid everywhere, then fully post-quantum. |
| Now | Remote server access (SSH) | Make sure the [hybrid post-quantum key exchange that recent OpenSSH versions use by default](https://www.openssh.com/pq.html) is actually negotiated, and find old servers and clients that fall back to older methods. | Switch off non-hybrid fallbacks where possible. | Hybrid key exchange only. |
| Next | Digital signatures and certificates | Plan the migration of Ed25519 SSH keys, ES256 login tokens and elliptic-curve certificates. OpenSSH 10.6 [reportedly](https://www.youtube.com/watch?v=NQruQGdaxL8) adds a hybrid key type that pairs Ed25519 with a post-quantum signature. | US government guidance: RSA with 3072-bit keys or the P-384 curve for new root certificates; RSA-2048 only for older systems. | ML-DSA ([FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)), with SLH-DSA ([FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)) as a backup. |
| Next | VPNs | For WireGuard, switch on its [pre-shared key option](https://www.wireguard.com/protocol/), as its creator has advised; a second version is in development. Ask other VPN vendors for their post-quantum plans. | Pre-shared keys. | A post-quantum VPN. |
| Next | Old keys | Replace any remaining 1024-bit RSA keys, and anything weaker. | RSA with 3072-bit keys. | Post-quantum algorithms. |
| Ongoing | Crypto-agility | Crypto-agility is the ability to switch encryption methods quickly. Make the choice of algorithm a configuration setting, not something written into code. Test the larger post-quantum keys and signatures against size limits in network packets, headers and storage. Put post-quantum plans into vendor contracts. | Abstraction layers around cryptography. | Algorithms can be swapped without rewriting software. |

## 10. The replacements

Shor's algorithm works because RSA and elliptic curves have a hidden repeating structure, which, once a quantum computer extracts it, can be used to recover the private key, as section 4 shows for RSA. The new standards are built on mathematical problems with no known repeating structure of that kind, so Shor's algorithm has nothing to extract. The main family is **[lattice cryptography](https://en.wikipedia.org/wiki/Lattice-based_cryptography)**. Picture a grid of points in hundreds of dimensions, drawn with skewed, awkward directions. Given a point near the grid, finding the closest grid point is extremely hard, unless you hold a secret "good" description of the grid, which acts as the private key. The version used in practice, called [Learning With Errors](https://en.wikipedia.org/wiki/Learning_with_errors), hides the secret inside equations with small random errors added.

In 2024 [NIST published the first post-quantum standards](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards):

| Standard | What it is used for | Based on |
|---|---|---|
| ML-KEM ([FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)) | Agreeing on encryption keys | Lattices |
| ML-DSA ([FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)) | Digital signatures | Lattices |
| SLH-DSA ([FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)) | Backup digital signatures | Hash functions |

**An honest caveat.** Lattice cryptography is not proven unbreakable; nothing in cryptography is. [Anthropic's 30 November papers](https://www.anthropic.com/news/discovering-cryptographic-weaknesses) described new theoretical quantum methods against lattice cryptography. [Reviewers found no practical impact today](https://blog.trailofbits.com/2026/12/01/answering-your-questions-about-anthropics-lattice-cryptography-results/), but research keeps moving.

That is why the recommended rollout is **[hybrid](https://www.rfc-editor.org/rfc/rfc10024.txt)**: a connection combines today's encryption with post-quantum encryption, so that it stays secure as long as either one holds. If X25519 turns out to be weakened, the ML-KEM half still protects hybrid traffic, and if ML-KEM turns out to be weaker than expected, X25519 still does.

For how ML-KEM, ML-DSA and SLH-DSA work, with runnable demos and the full size comparison, see [Technical Brief 2: Why lattices survive Shor](../rsa-lattice-2/technical-brief.md) and the [migration guide](../rsa-lattice-2/code/README.md).

## 11. Try the demo

This repository contains a runnable demonstration of how Shor's algorithm could be used to hack RSA, shown on the textbook toy key n = 3233 = 61 × 53 with the quantum step simulated on an ordinary computer. Alice creates a key pair, Bob encrypts the letter "A", and Eve, who sees only the public key and the encrypted message, factors n with Shor's algorithm, rebuilds Alice's private key and reads the message.

The quantum step comes in two versions. The **oracle** version treats it as a black box that returns the cycle length. The **simulated** version produces the measurements a real quantum computer would return, then runs the same classical steps a real attacker would use: continued fractions, combining several runs, and checking the result.

See the [README](../README.md) for installation on Linux, macOS and Windows. In short:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r rsa-lattice-1/code/requirements.txt
python rsa-lattice-1/code/demo.py                # simulated quantum step
python rsa-lattice-1/code/demo.py --mode oracle  # no numpy needed
python rsa-lattice-1/code/demo.py --a 2          # watch a bad choice of a get rejected

# run the tests
python -m unittest discover -s rsa-lattice-1/code/tests -t rsa-lattice-1/code -v
```

Eve's attack, from a default run (abridged):

```text
Eve knows: n = 3233, e = 17, c = 2790
Step 1 (classical): gcd(3, 3233) = 1
Step 2 (QUANTUM):   find the cycle length r of 3^x mod 3233
  [quantum run 1] Q = 2^24, measured y = 15,873,827
    continued fractions: 123/130 -> candidate r = 130
    check: 3^130 mod 3233 = 794 != 1 (only a divisor of r); run again and combine (lcm)
  [quantum run 2] Q = 2^24, measured y = 10,905,190
    continued fractions: 13/20 -> candidate r = 20
    check: 3^260 mod 3233 = 1  -> cycle length r = 260
Step 3: 3^130 mod 3233 = 794
Step 4: gcd(793, 3233) = 61, gcd(795, 3233) = 53
Step 5: phi = 3120, d = 17^-1 mod 3120 = 2753
Step 6: m = 2790^2753 mod 3233 = 65  ('A')

Eve's d = 2753   Alice's d = 2753   -> MATCH
```

The simulator has to calculate the cycle length internally to produce realistic measurements, because an ordinary computer cannot cheaply reproduce the quantum interference. The attacker's steps after the measurement are exactly what a real attack would run.

> Toy code for teaching: no padding and tiny primes. Do not use it to protect anything.

## 12. Sources

**This month's events**

- The Record: [US government warnings on cryptography](https://therecord.media/cisa-oncd-nsa-cryptography-warnings-quantum-resistance-guidance)
- NPR, 3 December: [AI companies say data encryption is at risk](https://www.npr.org/2026/12/03/nx-s1-6063516/nsa-and-ai-companies-say-data-encryption-is-at-risk-heres-what-that-means)
- The Hacker News: [Advisory urges immediate post-quantum migration](https://thehackernews.com/2026/12/nsa-urges-immediate-post-quantum.html)
- Decrypt, citing the Financial Times: [OpenAI and Anthropic haven't broken RSA](https://decrypt.co/384540/your-coins-are-fine-openai-and-anthropic-havent-broken-rsa-encryption)
- Filippo Valsorda: [What to make of the advisory](https://words.filippo.io/nsa-advisory/)
- The Information: [OpenAI and cryptography research](https://www.theinformation.com/articles/openai-tells-researchers-steer-clear-cryptography-breaking-math)
- Gizmodo: [Cloudflare chief executive's warning](https://gizmodo.com/cloudflare-ceo-sparks-massive-crypto-sell-off-with-encryption-warning-2000848670)
- Bitcoin Magazine: [Bitcoin Security Consortium](https://bitcoinmagazine.com/news/bitcoin-security-consortium-valsorda)
- Anthropic: [Discovering cryptographic weaknesses](https://www.anthropic.com/news/discovering-cryptographic-weaknesses)
- Trail of Bits: [On Anthropic's lattice cryptography results](https://blog.trailofbits.com/2026/12/01/answering-your-questions-about-anthropics-lattice-cryptography-results/)
- Schneier on Security, 30 November: [Will AI break cryptography this week?](https://www.schneier.com/blog/archives/2026/11/will-ai-break-cryptography-this-week.html)
- Fortune, 1 December: [The RSA rumour](https://fortune.com/2026/12/01/elon-musk-rsa-encryption-rumor-anthropic-claude-post-quantum-lattice-cryptography/)

**Factoring and quantum computing**

- Stephen A. Weis: [RSA-896](https://saweis.net/posts/rsa-896.html)
- IBM and the University of Chicago: [Computation on logical circuits](https://newsroom.ibm.com/2026-07-30-ibm-and-the-university-of-chicago-demonstrate-quantum-advantage,-establishing-trusted-quantum-computation-on-logical-circuits)
- PostQuantum: [Sharma and Lau resource estimates](https://postquantum.com/security-pqc/ai-shor-circuits-rsa-secp256k1/)
- Alice & Bob: [Shor's algorithm on cat qubits: 22,593 qubits for RSA-2048](https://arxiv.org/pdf/2610.37839)
- PostQuantum: [Alice & Bob and Iceberg estimates](https://postquantum.com/security-pqc/alice-bob-rsa-2048-cat-qubits/)
- Craig Gidney (2025): [Factoring 2048-bit RSA with under a million noisy qubits](https://arxiv.org/abs/2505.15917)
- [The state of factoring on quantum computers](https://arxiv.org/html/2410.14397v1)

**Standards**

- NIST: [Post-quantum cryptography standards](https://csrc.nist.gov/projects/post-quantum-cryptography)

*Events of 2 and 3 December come from press reports; check the primary statements before quoting them. Figures for quantum computers differ between sources, and several come from company announcements.*
