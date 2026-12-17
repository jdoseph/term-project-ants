# Related work and follow-up experiments

Reference notes for the report. Entries marked *unverified* were written from
memory or seen only as an abstract; check page numbers on Google Scholar before
citing.

## Double bridge and trail choice

1. Goss, S., Aron, S., Deneubourg, J.-L., & Pasteels, J. M. (1989). Self-organized
   shortcuts in the Argentine ant. *Naturwissenschaften*, 76, 579–581.
   The canonical double bridge: colonies choose the short branch, but a short
   branch added later is mostly ignored. Baseline for the sealing test.
2. Deneubourg, J.-L., Aron, S., Goss, S., & Pasteels, J. M. (1990). The
   self-organizing exploratory pattern of the Argentine ant. *Journal of Insect
   Behavior*, 3(2), 159–168. Simple per-ant trail rules give colony-level
   patterns; closest in spirit to this model.
3. Beckers, R., Deneubourg, J.-L., Goss, S., & Pasteels, J. M. (1990). Collective
   decision making through food recruitment. *Insectes Sociaux*, 37(3), 258–267.
4. Beckers, R., Deneubourg, J.-L., & Goss, S. (1992). Trails and U-turns in the
   selection of a path by the ant *Lasius niger*. *Journal of Theoretical
   Biology*, 159(4), 397–415. Short-path choice comes mostly from U-turns, which
   depend on geometry and trail strength.
5. Reid, C. R., Sumpter, D. J. T., & Beekman, M. (2011). Optimisation in a natural
   system: Argentine ants solve the Towers of Hanoi. *Journal of Experimental
   Biology*, 214(1), 50–58. Counterpoint to Goss 1989: colonies re-route after a
   blockage, helped by exploration pheromone.
6. Ramsch, K., Reid, C. R., Beekman, M., & Middendorf, M. (2012). A mathematical
   model of foraging in a dynamic environment by trail-laying Argentine ants.
   *Journal of Theoretical Biology*, 306, 32–45. Closest model to this setup
   (*abstract only*).

## Geometry, U-turns, multiple pheromones

7. Dussutour, A., Fourcassié, V., Helbing, D., & Deneubourg, J.-L. (2004). Optimal
   traffic organization in ants under crowded conditions. *Nature*, 428, 70–73.
   About crowding, not branch angles.
8. Garnier, S., Guérécheau, A., Combe, M., Fourcassié, V., & Theraulaz, G. (2009).
   Path selection and foraging efficiency in Argentine ant transport networks.
   *Behavioral Ecology and Sociobiology*, 63, 1167–1179. Ants prefer the branch
   that deviates least from their heading (*pages unverified*).
9. Dussutour, A., Nicolis, S. C., Shephard, G., Beekman, M., & Sumpter, D. J. T.
   (2009). The role of multiple pheromones in food recruitment by ants. *Journal
   of Experimental Biology*, 212, 2337–2348. Two pheromones let colonies track
   change; supports the two-field design (*author list unverified*).

## Cognition and ant colony optimisation (*unverified, standard references*)

10. Hutchins, E. (1995). *Cognition in the Wild*. MIT Press.
11. Clark, A., & Chalmers, D. (1998). The extended mind. *Analysis*, 58(1), 7–19.
12. Dorigo, M., Maniezzo, V., & Colorni, A. (1996). Ant System: optimization by a
    colony of cooperating agents. *IEEE Transactions on Systems, Man, and
    Cybernetics, Part B*, 26(1), 29–41.
13. Dorigo, M., & Stützle, T. (2004). *Ant Colony Optimization*. MIT Press.
    Evaporation as forgetting: avoids early lock-in, enables adaptation.
14. Bodová, K., et al. (2024). *Swarm Intelligence*. doi:10.1007/s11721-024-00237-8.
    Foraging in a dynamic environment with a minimal number of pheromones
    (*title only*).

No paper found that sweeps evaporation rate against adaptability directly; the
trade-off is stated in Dorigo & Stützle (2004) and Ramsch et al. (2012).

## Cheap follow-up experiments

1. **Finer evaporation sweep**: short-route share and recovery time against
   evaporation rate; expect a trade-off between commitment and adaptability.
2. **Late shortcut**: start with only the long gap open, open the short one
   later. Tests Goss 1989 against Reid 2011.
3. **More ablations**: freeze evaporation after convergence, remove U-turns
   (cf. Beckers 1992, Dussutour 2009).
4. **Heading bias at forks** (Garnier 2009): check the short-route choice survives.
5. **Where is the memory?** Wipe the scent fields mid-run versus resetting every
   ant's internal state. If the wipe hurts far more, the colony's memory lives
   in the environment (Hutchins 1995; Clark & Chalmers 1998).
