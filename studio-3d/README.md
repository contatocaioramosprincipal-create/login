# AXIS 3D Studio — piloto v1

Pipeline sem dependências npm para gerar GLB reproduzível a partir do manifesto. Visualizador Three.js separado da home V5. Blender é uma etapa opcional de acabamento offline.

- axis-scene.json: objetos, escala, materiais e orientação.
- engine.mjs / build.mjs: geração e validações básicas GLB.
- axis-signature.glb.b64: artefato portátil codificado, visualizador o decodifica e oferece GLB real.
- render.py: importação GLB, Cycles, luzes, HDRI opcional, render PNG, BLEND e exportação GLB com manifesto SHA-256.
- run.ps1: executa geração e, quando solicitado, Blender CPU, sem instalar programas, enviar segredos ou consumir RunPod.
- index.html: demonstração em navegador.

Execute no diretório studio-3d: `node build.mjs` ou no Windows `powershell -NoProfile -File .\run.ps1 -Render`. Use `-Blender C:\...\blender.exe` e `-Hdri C:\...\studio.hdr` se necessário. Não execute como administrador. O renderer é limitado a duas threads e 128 samples, sem alocação de GPU externa. Não integra ainda o Router: ele só oferece templates fechados. Não modificar esse controle de autorização. O próximo passo é um template dedicado com manifesto validado, limites de recursos, artefatos com hashes e retorno de status, após instalação autorizada no host. Não publique modelos/artefatos de clientes neste preview sem revisão de privacidade. Não confundir o piloto procedural com render fotorrealista.