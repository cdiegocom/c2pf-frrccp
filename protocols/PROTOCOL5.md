# Fifth protocol (C2PF, CIbSE 2027) - application to new workloads, fixed on 2026-12-24 before the objectives were extracted and compared

Status: exploratory, not registered externally.
Known when this was written: the four products exist, each service has a file with objectives, three of those files had been read, and it was known that at least two of the designs use three availability zones and serverless computing. No count, class or comparison had been produced.

## Cases
Cases D, E, F and G: four software products of the author, in development, designed without a sizing class. All services with an objectives file in the current tree enter; copies, backups and discarded folders do not. Names, domains, regions, prices and business rules stay out of the package. The table with names stays in a private folder.

## Question
Can the selection rule be applied before any usage exists, and how does the architecture it prescribes compare with the one designed?

## Step 1. Applicability
For each service: is there a numeric target of (a) success or availability over a window, (b) latency, (c) recovery time or point? The success target is the RLO of the paper. A percentage that measures something other than requests or operations that succeed does not count as (a).

## Step 2. Class
Least first-generation class that attains the strictest success target of the service, with availability composed over k = 1 to 5 layers in series, k = 5 being the case of the paper. Load is not used, because no product has measured load, and none is assumed. The class of a product is that of its strictest service, because the services share network and database.

## Step 3. Comparison with the design
For each product, the attributes of the class that a template or a design document can confirm are compared: zones, database availability, disaster recovery, front-end delivery, scaling limits of computing, caching nodes. Result per attribute: meets (equal), exceeds, falls short, does not apply (the class value has no counterpart, as nodes in serverless computing). The evidence is the infrastructure template first and the document second. The value for the production environment is used.

## Limits fixed in advance
The author created the framework and designed the four products under one house method, so agreement is not independent evidence, and if the house method itself prescribes a value the paper says so. No product is measured in production here, so nothing is said about accuracy. Results that go against the classes are reported.

## Amendment 1 (2026-12-24, after the objectives were listed and before any class or comparison was produced)
The files mix four kinds of target, so each is typed by its indicator: R, share of synchronous requests or calls that succeed; A, share of asynchronous events, messages or publishing minutes that succeed; J, share of scheduled jobs, or of work finished on time; I, invariant (a rule of the business that must never be broken, or any target of 100%). Step 2 uses R as the main reading. R and A together are the sensitivity reading. J and I do not enter: a job can be repeated, and no finite redundancy attains 100%. Services with no R are counted as such. Parts of a product with their own objectives file (operator console, shared platform) count as services.

## Amendment 2 (2026-12-24, before the classes were computed)
A file with no target at all is not a unit (one file). A target of latency written as a share of requests counts as latency. The class is computed by service and for the product, at k = 1 and k = 5, and the depths between them are checked. Origin failover, copies in another region and the region where the product runs are read separately, because the class lists them in different layers.

## Note (2026-12-24, after all results)
The author stated that Case E was already in use. "In development" and "before any usage exists" above hold only for Cases D, F and G. No usage data of any product was read, and no count, class or comparison changes. The paper says so and gives the count of services with a request target also without Case E.
