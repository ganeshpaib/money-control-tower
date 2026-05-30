import 'package:go_router/go_router.dart';
import 'package:money_control_tower/core/widgets/app_shell.dart';
import 'package:money_control_tower/features/upload/upload_screen.dart';
import 'package:money_control_tower/features/dashboard/dashboard_screen.dart';
import 'package:money_control_tower/features/transactions/transactions_screen.dart';
import 'package:money_control_tower/features/categories/categories_screen.dart';
import 'package:money_control_tower/features/rules/rules_screen.dart';

final router = GoRouter(
  initialLocation: '/dashboard',
  routes: [
    ShellRoute(
      builder: (context, state, child) => AppShell(child: child),
      routes: [
        GoRoute(
            path: '/dashboard',
            builder: (_, __) => const DashboardScreen()),
        GoRoute(path: '/upload', builder: (_, __) => const UploadScreen()),
        GoRoute(
            path: '/transactions',
            builder: (_, __) => const TransactionsScreen()),
        GoRoute(
            path: '/categories',
            builder: (_, __) => const CategoriesScreen()),
        GoRoute(path: '/rules', builder: (_, __) => const RulesScreen()),
      ],
    ),
  ],
);
