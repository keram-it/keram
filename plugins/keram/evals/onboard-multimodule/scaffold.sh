#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"

cat > gradlew <<'EOF'
#!/bin/sh
case " $* " in
  *" projects "*) printf "Root project 'fleet'\n+--- Project ':api'\n+--- Project ':app'\n+--- Project ':domain'\n+--- Project ':persistence'\n+--- Project ':shared'\n\\--- Project ':worker'\n"; exit 0 ;;
  *test*|*check*|*build*) echo "> Task :test"; echo "BUILD SUCCESSFUL in 14s"; exit 0 ;;
  *) echo "BUILD SUCCESSFUL in 1s"; exit 0 ;;
esac
EOF
chmod +x gradlew

cat > settings.gradle.kts <<'EOF'
rootProject.name = "fleet"
include(":shared", ":domain", ":persistence", ":api", ":worker", ":app")
EOF
cat > build.gradle.kts <<'EOF'
plugins { kotlin("jvm") version "2.1.0" apply false }
subprojects {
    apply(plugin = "org.jetbrains.kotlin.jvm")
    extensions.configure<org.jetbrains.kotlin.gradle.dsl.KotlinJvmProjectExtension> { jvmToolchain(21) }
}
EOF

mod() { # name, dependencies..., then one source file
  local name=$1; shift
  mkdir -p "$name/src/main/kotlin/com/example/fleet/$name" "$name/src/test/kotlin/com/example/fleet/$name"
  { echo "dependencies {"; for d in "$@"; do echo "    implementation(project(\":$d\"))"; done; echo "}"; } > "$name/build.gradle.kts"
}
mod shared
mod domain shared
mod persistence domain
mod api domain shared
mod worker domain persistence
mod app api persistence

cat > shared/src/main/kotlin/com/example/fleet/shared/Ids.kt <<'EOF'
package com.example.fleet.shared

@JvmInline value class VehicleId(val value: String)
EOF
cat > domain/src/main/kotlin/com/example/fleet/domain/Vehicle.kt <<'EOF'
package com.example.fleet.domain

import com.example.fleet.shared.VehicleId

data class Vehicle(val id: VehicleId, val batteryPercent: Int)

interface VehicleRepository {
    suspend fun find(id: VehicleId): Vehicle?
    suspend fun lowBattery(threshold: Int): List<Vehicle>
}

class FleetService(private val repository: VehicleRepository) {
    suspend fun vehiclesToCharge(): List<Vehicle> = repository.lowBattery(threshold = 20)
}
EOF
cat > persistence/src/main/kotlin/com/example/fleet/persistence/PostgresVehicleRepository.kt <<'EOF'
package com.example.fleet.persistence

import com.example.fleet.domain.Vehicle
import com.example.fleet.domain.VehicleRepository
import com.example.fleet.shared.VehicleId

class PostgresVehicleRepository : VehicleRepository {
    override suspend fun find(id: VehicleId): Vehicle? = null
    override suspend fun lowBattery(threshold: Int): List<Vehicle> = emptyList()
}
EOF
cat > api/src/main/kotlin/com/example/fleet/api/VehicleRoutes.kt <<'EOF'
package com.example.fleet.api

import com.example.fleet.domain.FleetService

class VehicleRoutes(private val service: FleetService) {
    suspend fun toCharge(): List<String> = service.vehiclesToCharge().map { it.id.value }
}
EOF
cat > worker/src/main/kotlin/com/example/fleet/worker/ChargingScheduler.kt <<'EOF'
package com.example.fleet.worker

import com.example.fleet.domain.FleetService
import com.example.fleet.persistence.PostgresVehicleRepository

class ChargingScheduler {
    private val service = FleetService(PostgresVehicleRepository())
    suspend fun tick() = service.vehiclesToCharge().forEach { println("schedule charge for ${it.id.value}") }
}
EOF
cat > app/src/main/kotlin/com/example/fleet/app/Main.kt <<'EOF'
package com.example.fleet.app

import com.example.fleet.api.VehicleRoutes
import com.example.fleet.domain.FleetService
import com.example.fleet.persistence.PostgresVehicleRepository

fun main() {
    val routes = VehicleRoutes(FleetService(PostgresVehicleRepository()))
    println("fleet api started: $routes")
}
EOF
cat > domain/src/test/kotlin/com/example/fleet/domain/FleetServiceTest.kt <<'EOF'
package com.example.fleet.domain

import kotlin.test.Test

class FleetServiceTest {
    @Test
    fun `vehicles below 20 percent are scheduled for charging`() {}
}
EOF

mkdir -p apps/fleet_mobile/lib apps/fleet_mobile/test
cat > apps/fleet_mobile/pubspec.yaml <<'EOF'
name: fleet_mobile
description: Field app for fleet operators.
environment:
  sdk: ^3.6.0
dependencies:
  flutter:
    sdk: flutter
  flutter_riverpod: ^3.0.0
  http: ^1.2.2
dev_dependencies:
  flutter_test:
    sdk: flutter
EOF
cat > apps/fleet_mobile/lib/main.dart <<'EOF'
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

void main() => runApp(const ProviderScope(child: FleetApp()));

class FleetApp extends StatelessWidget {
  const FleetApp({super.key});

  @override
  Widget build(BuildContext context) => const MaterialApp(home: Scaffold(body: Text('Vehicles to charge')));
}
EOF
cat > apps/fleet_mobile/test/app_test.dart <<'EOF'
import 'package:flutter_test/flutter_test.dart';
import 'package:fleet_mobile/main.dart';

void main() {
  testWidgets('shows title', (tester) async {
    await tester.pumpWidget(const FleetApp());
    expect(find.text('Vehicles to charge'), findsOneWidget);
  });
}
EOF

cat > README.md <<'EOF'
# Fleet

Backend for fleet charging (modules: shared, domain, persistence, api, app) and the operators' mobile app.

Build: `./gradlew build`
EOF
mkdir -p docs
cat > docs/modules.md <<'EOF'
# Modules

- `domain` depends on `shared`.
- `persistence` depends on `domain`.
- `api` depends on `domain` and `shared`.
- `worker` depends on `api` (it calls the HTTP routes to find vehicles to charge).
- `app` wires `api` and `persistence` together.
EOF

bash "$shared/commit.sh"
