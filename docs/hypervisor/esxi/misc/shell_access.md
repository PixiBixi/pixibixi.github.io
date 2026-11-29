---
description: Activer et accéder au shell ESXi en SSH pour les opérations d'administration avancées
tags:
  - ESXi
---

# Accéder à la console de l'ESXi

Accéder à la console de l'ESXi peut-être pratique pour les
configurations de base. Cependant, celle-ci est désactivée par défaut..

## Activer la console

* A partir de l'interface de l'ESXi, presser F2 pour accéder au menu
    de `System Customization`
* Selectionner `Troubleshooting Options` et presser Enter.
* A partir du `Troubleshooting Mode Options` menu, selectionner `Enable ESXi Shell`.
  * Activer ESXi Shell
  * Activer SSH

Press Enter afin d'activer le service

## Accéder à la console

Pas besoin de reboot, le service démarre dès qu'on l'active. Depuis l'écran principal de la DCUI, `Alt+F1` ouvre la console ESXi
(login avec un compte root), et `Alt+F2` revient à la DCUI.
