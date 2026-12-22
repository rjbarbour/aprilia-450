#!/bin/sh
# least gaps round each injector: other throttle body, other injector, both heads, both valve covers, own throttle body's neighbours
cd /home/claude/cad-54f0
/home/claude/gen/cad project --gap front.injector:rear.throttle,rear.injector,front.head,rear.head,front.cover,rear.cover,front.throttle --gap rear.injector:front.throttle,front.injector,front.head,rear.head,front.cover,rear.cover,rear.throttle --gap front.throttle:rear.throttle,front.head,rear.head,front.cover,rear.cover,covers.mount_spacer --gap rear.throttle:front.head,rear.head,front.cover,rear.cover,covers.mount_spacer,lube.breather_union 2>&1 | grep -E "^Gaps from|^GAP|^OVERLAP|ERROR" | cut -c1-110
