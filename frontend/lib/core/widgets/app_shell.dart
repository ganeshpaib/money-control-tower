import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

class AppShell extends StatelessWidget {
  final Widget child;
  const AppShell({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    final location = GoRouterState.of(context).uri.toString();

    final destinations = [
      (icon: Icons.dashboard_outlined, label: 'Dashboard', path: '/dashboard'),
      (icon: Icons.upload_file_outlined, label: 'Upload', path: '/upload'),
      (icon: Icons.list_alt_outlined, label: 'Transactions', path: '/transactions'),
      (icon: Icons.category_outlined, label: 'Categories', path: '/categories'),
      (icon: Icons.rule_outlined, label: 'Rules', path: '/rules'),
    ];

    final selectedIndex =
        destinations.indexWhere((d) => location.startsWith(d.path));

    return Scaffold(
      body: Row(
        children: [
          NavigationRail(
            backgroundColor: Colors.white,
            selectedIndex: selectedIndex < 0 ? 0 : selectedIndex,
            labelType: NavigationRailLabelType.all,
            leading: Padding(
              padding: const EdgeInsets.symmetric(vertical: 24),
              child: Text(
                'MCT',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.bold,
                      color: const Color(0xFF6366F1),
                    ),
              ),
            ),
            destinations: destinations
                .map((d) => NavigationRailDestination(
                      icon: Icon(d.icon),
                      label: Text(d.label),
                    ))
                .toList(),
            onDestinationSelected: (i) => context.go(destinations[i].path),
          ),
          const VerticalDivider(width: 1),
          Expanded(child: child),
        ],
      ),
    );
  }
}
