import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:money_control_tower/app/routes.dart';
import 'package:money_control_tower/app/theme.dart';

class App extends ConsumerWidget {
  const App({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return MaterialApp.router(
      title: 'Money Control Tower',
      theme: buildTheme(),
      routerConfig: router,
    );
  }
}
