# k8s-20 :10443 assessment (epoch 2)
## service
ingress-nginx validating admission webhook; unauthenticated POST AdmissionReview -> 200; GET -> 400
## injection
path newline reaches generated nginx cfg (line 583+), confined to location context; snippet disabled; denylist blocks /etc/passwd,/etc/shadow,/var/run/secrets literals; bypass via ./ works; include gives existence+parse oracle, NO content readback; load_module not allowed here (no RCE); no flag in common FS paths.
